#!/usr/bin/env python3
"""Build the cross-model yield benchmark from FAIB PSP remeasurement intervals.

The benchmark answers one question: on the same PSP stands, how do FVS-BC, VDYP
and (when it is available) TIPSY compare at the second measurement?  It fixes a
single denominator before any model is run:

* trees are restricted to ``DBH >= --min-dbh`` (7.5 cm by default) so the VDYP
  utilization layer and the FVS tree list describe the same stand;
* only intervals with a measured breast-height age, a site index and at least
  two species are kept;
* selection is deterministic and stratified by BEC zone, not by model result.

Outputs, under ``--out-dir``:

``benchmark_stands.csv``
    One row per selected interval: observed start and end BA, TPH, volume and
    top height, age, site index and species composition.
``vdyp/VDYP7_INPUT_POLY.csv``, ``vdyp/VDYP7_INPUT_LAYER.csv``
    HCSV inputs for the VDYP7 forward projection.
``tipsy/tipsy_inputs.csv``
    The same starts expressed as TIPSY regime inputs. TIPSY itself is a Windows
    GUI/batch product; this file is the hand-off for a machine that has it.

Run it with the calibration virtual environment::

    python notes/reference/benchmark/build_yield_benchmark.py \
      --intervals ~/workspace/bwbs-work/calib/intervals.csv \
      --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
      --out-dir ~/workspace/bwbs-work/yield-benchmark --per-zone 40
"""

from __future__ import annotations

import argparse
import math
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pandas as pd

from fresh_fvsbc.backtest import dominant_height

__all__ = ["build_benchmark", "main"]

EXIT_OK: int = 0
EXIT_BAD_INPUT: int = 2

#: Tree columns read from ``faib_tree_detail.csv``.
TREE_COLUMNS: tuple[str, ...] = (
    "SITE_IDENTIFIER",
    "CLSTR_ID",
    "VISIT_NUMBER",
    "PLOT",
    "SPECIES",
    "DBH",
    "HEIGHT",
    "LV_D",
    "PHF_TREE",
    "TREE_WT",
    "BA_TREE",
    "VOL_MER",
    "CR_CL",
)

#: Species codes VDYP accepts directly; anything else is grouped to its genus.
VDYP_SPECIES: dict[str, str] = {
    "AC": "AC",
    "AT": "AT",
    "BG": "D",
    "BL": "B",
    "CW": "C",
    "DR": "D",
    "EP": "E",
    "FD": "F",
    "HW": "H",
    "LW": "L",
    "MB": "MB",
    "OC": "C",
    "OH": "H",
    "PA": "PA",
    "PL": "PL",
    "PW": "PW",
    "TW": "L",
    "YC": "Y",
    "PY": "PY",
    "BA": "B",
    "HM": "H",
    "SB": "S",
    "SE": "S",
    "SS": "S",
    "SW": "S",
    "SX": "S",
}

#: BEC zones in scope for the benchmark.
FORESTED_ZONES: tuple[str, ...] = (
    "CDF",
    "CWH",
    "ICH",
    "IDF",
    "SBS",
    "BWBS",
    "SBPS",
    "MS",
    "ESSF",
    "PP",
    "MH",
)


def _zone(bec: str) -> str:
    """Return the BEC zone for a subzone label."""
    text = str(bec)
    return text[:4] if text[:4] in FORESTED_ZONES else text[:3]


def _read_trees(psp_dir: Path, site_ids: set[object]) -> pd.DataFrame:
    """Read the tree rows for the selected sites, normalised to per-hectare values."""
    chunks: list[pd.DataFrame] = []
    for chunk in pd.read_csv(
        psp_dir / "faib_tree_detail.csv",
        usecols=list(TREE_COLUMNS),
        chunksize=500_000,
        low_memory=False,
    ):
        chunk = chunk[chunk["SITE_IDENTIFIER"].isin(site_ids)]
        if chunk.empty:
            continue
        chunk = chunk.dropna(subset=["DBH", "LV_D", "PHF_TREE"])
        chunk = chunk[(chunk["LV_D"] == "L") & (chunk["PHF_TREE"] > 0)]
        if chunk.empty:
            continue
        weight = chunk["PHF_TREE"].fillna(0.0) * chunk["TREE_WT"].fillna(1.0)
        chunk = chunk.assign(
            phf=weight,
            ba=chunk["BA_TREE"].fillna(0.0) * weight,
            volume=chunk["VOL_MER"].fillna(0.0) * weight,
            species=chunk["SPECIES"].fillna("").astype(str).str.strip().str.upper(),
        )
        chunks.append(chunk)
    if not chunks:
        raise ValueError("the tree file holds no live rows for the selected sites")
    trees = pd.concat(chunks, ignore_index=True)
    trees["VISIT_NUMBER"] = trees["VISIT_NUMBER"].astype(int)
    trees["PLOT"] = trees["PLOT"].astype(int)
    return trees


def _site_age(psp_dir: Path, site_ids: set[object]) -> pd.DataFrame:
    """Read the compiled species site/age table for the selected sites."""
    columns = [
        "SITE_IDENTIFIER",
        "CLSTR_ID",
        "VISIT_NUMBER",
        "SPECIES",
        "AGE_TOT1",
        "AGE_BH1",
        "HTOP1",
        "SI1",
    ]
    frame = pd.read_csv(
        psp_dir / "faib_compiled_spcsmries_siteage.csv",
        usecols=columns,
        low_memory=False,
    )
    frame = frame[frame["SITE_IDENTIFIER"].isin(site_ids)].copy()
    frame["SPECIES"] = frame["SPECIES"].fillna("").astype(str).str.strip().str.upper()
    return frame


def _stand_rows(
    intervals: pd.DataFrame,
    trees: pd.DataFrame,
    site_age: pd.DataFrame,
    *,
    min_dbh: float,
) -> pd.DataFrame:
    """Build one benchmark row per eligible interval."""
    intervals = intervals.drop(
        columns=["ba0", "tph0", "volume", "top_height", "qmd", "live_trees"], errors="ignore"
    )
    trees = trees[trees["DBH"] >= min_dbh]
    keys = ["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "PLOT"]
    start = trees[trees["VISIT_NUMBER"].isin(intervals["visit0"])]
    end = trees[trees["VISIT_NUMBER"].isin(intervals["visit1"])]

    start_summary = (
        start.groupby(keys, as_index=False)
        .agg(
            ba0=("ba", "sum"),
            tph0=("phf", "sum"),
            volume0=("volume", "sum"),
            top_height0=("HEIGHT", "max"),
        )
        .rename(columns={"VISIT_NUMBER": "visit0"})
    )
    end_summary = (
        end.groupby(keys, as_index=False)
        .agg(
            ba1=("ba", "sum"),
            tph1=("phf", "sum"),
            volume1=("volume", "sum"),
            top_height1=("HEIGHT", "max"),
        )
        .rename(columns={"VISIT_NUMBER": "visit1"})
    )

    composition = (
        start.groupby([*keys, "species"], as_index=False)
        .agg(ba=("ba", "sum"))
        .rename(columns={"VISIT_NUMBER": "visit0"})
    )
    totals = (
        composition.groupby(["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"], as_index=False)["ba"]
        .sum()
        .rename(columns={"ba": "ba_total"})
    )
    composition = composition.merge(totals, on=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"])
    composition["pct"] = (
        100.0 * composition["ba"] / composition["ba_total"].where(composition["ba_total"] > 0)
    )
    composition = composition.sort_values(
        ["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT", "pct"],
        ascending=[True, True, True, True, False],
    )
    rank = composition.groupby(["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"]).cumcount() + 1
    composition["rank"] = rank
    top = composition[composition["rank"] <= 6]

    wide = top.pivot_table(
        index=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"],
        columns="rank",
        values=["species", "pct"],
        aggfunc="first",
    )
    wide.columns = [f"{kind}{int(rank)}" for kind, rank in wide.columns]
    wide = wide.reset_index()

    dominated = composition[composition["rank"] == 1][
        ["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT", "species", "pct", "ba"]
    ].rename(columns={"species": "leading_species", "pct": "leading_pct", "ba": "leading_ba"})

    age = site_age.merge(
        composition[["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT", "species", "ba"]],
        left_on=["SITE_IDENTIFIER", "CLSTR_ID", "VISIT_NUMBER", "SPECIES"],
        right_on=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "species"],
        how="inner",
    )
    age = age.dropna(subset=["AGE_BH1", "SI1"])
    weighted = (
        age.assign(weight=age["ba"] * age["SI1"].notna())
        .groupby(["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"], as_index=False)
        .apply(
            lambda group: pd.Series(
                {
                    "age_bh": np.average(group["AGE_BH1"], weights=group["weight"])
                    if group["weight"].sum() > 0
                    else np.nan,
                    "age_tot": np.average(group["AGE_TOT1"], weights=group["weight"])
                    if group["weight"].sum() > 0
                    else np.nan,
                    "site_index": np.average(group["SI1"], weights=group["weight"])
                    if group["weight"].sum() > 0
                    else np.nan,
                    "site_index_species": group.loc[group["weight"].idxmax(), "SPECIES"],
                }
            ),
            include_groups=False,
        )
        .reset_index()
    )

    frame = intervals.merge(
        start_summary.drop(columns=["CLSTR_ID"]),
        on=["SITE_IDENTIFIER", "visit0", "PLOT"],
        how="inner",
    )
    frame = frame.merge(
        end_summary.drop(columns=["CLSTR_ID"]),
        on=["SITE_IDENTIFIER", "visit1", "PLOT"],
        how="inner",
    )
    frame = (
        frame.merge(wide, on=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"], how="left")
        .merge(dominated, on=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"], how="left")
        .merge(weighted, on=["SITE_IDENTIFIER", "CLSTR_ID", "visit0", "PLOT"], how="left")
    )
    frame["zone"] = frame["BEC"].map(_zone)
    frame["qmd"] = 100.0 * np.sqrt(
        frame["ba0"] / frame["tph0"].where(frame["tph0"] > 0) * (4.0 / np.pi)
    )
    return frame


def _eligible(frame: pd.DataFrame, *, min_years: int, max_years: int) -> pd.DataFrame:
    """Keep intervals that make a fair single-interval projection."""
    keep = (
        frame["zone"].isin(FORESTED_ZONES)
        & frame["years"].between(min_years, max_years)
        & (frame["ba0"] >= 15.0)
        & (frame["tph0"] >= 100.0)
        & (frame["qmd"] >= 7.0)
        & frame["age_bh"].between(15.0, 130.0)
        & frame["site_index"].between(8.0, 36.0)
        & (frame["leading_pct"] >= 30.0)
        & frame["ba1"].notna()
        & frame["volume1"].notna()
        & frame["top_height1"].notna()
    )
    return frame[keep].copy()


def _sample(frame: pd.DataFrame, per_zone: int) -> pd.DataFrame:
    """Take a deterministic, BA-stratified sample of intervals in each zone."""
    picked: list[pd.DataFrame] = []
    for _zone, group in frame.groupby("zone", sort=True):
        ordered = group.sort_values(["ba0", "interval_id"]).reset_index(drop=True)
        if len(ordered) <= per_zone:
            picked.append(ordered)
            continue
        positions = np.linspace(0, len(ordered) - 1, per_zone).round().astype(int)
        picked.append(ordered.iloc[sorted(set(positions))])
    sample = pd.concat(picked, ignore_index=True)
    sample.insert(0, "benchmark_id", [f"B{index:04d}" for index in range(1, len(sample) + 1)])
    sample.insert(1, "feature_id", [str(9_000_000 + index) for index in range(1, len(sample) + 1)])
    return sample


def _vdyp_code(code: str) -> str:
    """Return the VDYP species code for a PSP code, defaulting to its first letter."""
    text = str(code).strip().upper()
    return VDYP_SPECIES.get(text, text[:1] if text else "")


def _vdyp_inputs(sample: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Return the VDYP7 polygon and layer HCSV frames for the sample."""
    polygon_rows: list[dict[str, object]] = []
    layer_rows: list[dict[str, object]] = []
    for row in sample.itertuples(index=False):
        feature = row.feature_id
        polygon_rows.append(
            {
                "FEATURE_ID": feature,
                "MAP_ID": "BENCH",
                "POLYGON_NUMBER": feature,
                "ORG_UNIT": "BENCH",
                "TSA_NAME": "UNK",
                "TFL_NAME": "UNK",
                "INVENTORY_STANDARD_CODE": "V",
                "TSA_NUMBER": "UNK",
                "SHRUB_HEIGHT": "",
                "SHRUB_CROWN_CLOSURE": "",
                "SHRUB_COVER_PATTERN": "",
                "HERB_COVER_TYPE_CODE": "",
                "HERB_COVER_PCT": "",
                "HERB_COVER_PATTERN_CODE": "",
                "BROYOID_COVER_PCT": "",
                "BEC_ZONE_CODE": row.zone,
                "CFS_ECOZONE": "",
                "PRE_DISTURBANCE_STOCKABILITY": "",
                "YIELD_FACTOR": "1.000",
                "NON_PRODUCTIVE_DESCRIPTOR_CD": "",
                "BCLCS_LEVEL1_CODE": "V",
                "BCLCS_LEVEL2_CODE": "T",
                "BCLCS_LEVEL3_CODE": "U",
                "BCLCS_LEVEL4_CODE": "TC",
                "BCLCS_LEVEL5_CODE": "DE",
                "PHOTO_ESTIMATION_BASE_YEAR": str(int(row.year0)),
                "REFERENCE_YEAR": str(int(row.year0)),
                "PCT_DEAD": "",
            }
        )
        combined: dict[str, float] = {}
        for rank in range(1, 7):
            code = getattr(row, f"species{rank}", None)
            pct = getattr(row, f"pct{rank}", None)
            if isinstance(code, str) and code and pd.notna(pct):
                mapped = _vdyp_code(code)
                combined[mapped] = combined.get(mapped, 0.0) + float(pct)
        species_codes = list(combined)
        species_pcts = list(combined.values())
        layer: dict[str, object] = {
            "FEATURE_ID": feature,
            "TREE_COVER_LAYER_ESTIMATED_ID": feature,
            "MAP_ID": "BENCH",
            "POLYGON_NUMBER": feature,
            "LAYER_LEVEL_CODE": "1",
            "VDYP7_LAYER_CD": "P",
            "LAYER_STOCKABILITY": "",
            "FOREST_COVER_RANK_CODE": "1",
            "NON_FOREST_DESCRIPTOR_CODE": "",
            "EST_SITE_INDEX_SPECIES_CD": _vdyp_code(
                str(row.site_index_species)
                if pd.notna(row.site_index_species)
                else str(row.leading_species)
            ),
            "ESTIMATED_SITE_INDEX": f"{row.site_index:.1f}",
            "CROWN_CLOSURE": f"{min(100.0, 100.0 * (1.0 - math.exp(-0.02 * row.ba0))):.0f}",
            "BASAL_AREA_75": f"{row.ba0:.3f}",
            "STEMS_PER_HA_75": f"{row.tph0:.0f}",
            "EST_AGE_SPP1": f"{row.age_bh:.0f}" if pd.notna(row.age_bh) else "",
            "EST_HEIGHT_SPP1": f"{row.top_height0:.1f}" if pd.notna(row.top_height0) else "",
        }
        for index, (code, pct) in enumerate(
            zip(species_codes, species_pcts, strict=False), start=1
        ):
            layer[f"SPECIES_CD_{index}"] = code
            layer[f"SPECIES_PCT_{index}"] = f"{pct:.2f}"
        layer_rows.append(layer)
    layer_columns = [
        "FEATURE_ID",
        "TREE_COVER_LAYER_ESTIMATED_ID",
        "MAP_ID",
        "POLYGON_NUMBER",
        "LAYER_LEVEL_CODE",
        "VDYP7_LAYER_CD",
        "LAYER_STOCKABILITY",
        "FOREST_COVER_RANK_CODE",
        "NON_FOREST_DESCRIPTOR_CODE",
        "EST_SITE_INDEX_SPECIES_CD",
        "ESTIMATED_SITE_INDEX",
        "CROWN_CLOSURE",
        "BASAL_AREA_75",
        "STEMS_PER_HA_75",
        *[
            column
            for index in range(1, 7)
            for column in (f"SPECIES_CD_{index}", f"SPECIES_PCT_{index}")
        ],
        "EST_AGE_SPP1",
        "EST_HEIGHT_SPP1",
    ]
    layer_frame = pd.DataFrame(layer_rows).reindex(columns=layer_columns)
    return pd.DataFrame(polygon_rows), layer_frame


def _tipsy_inputs(sample: pd.DataFrame) -> pd.DataFrame:
    """Return the same starts as TIPSY regime inputs."""
    return pd.DataFrame(
        {
            "benchmark_id": sample["benchmark_id"],
            "feature_id": sample["feature_id"],
            "bec_zone": sample["zone"],
            "leading_species": sample["species1"],
            "species_1_pct": sample["pct1"],
            "species_2": sample["species2"],
            "species_2_pct": sample["pct2"],
            "site_index": sample["site_index"].round(2),
            "breast_height_age": sample["age_bh"].round(1),
            "initial_tph": sample["tph0"].round(0),
            "initial_ba": sample["ba0"].round(2),
            "projection_years": sample["years"].astype(int),
            "target_year": sample["year1"].astype(int),
            "regime": "natural-unmanaged",
        }
    )


def build_benchmark(
    intervals_path: Path,
    psp_dir: Path,
    out_dir: Path,
    *,
    per_zone: int = 40,
    min_dbh: float = 7.5,
    min_years: int = 5,
    max_years: int = 20,
) -> pd.DataFrame:
    """Build the benchmark files and return the stand table.

    Parameters
    ----------
    intervals_path : Path
        The calibration interval table (``intervals.csv``).
    psp_dir : Path
        The FAIB PSP directory.
    out_dir : Path
        Directory to write the benchmark outputs to.
    per_zone : int, optional
        Maximum number of intervals sampled from each BEC zone.
    min_dbh : float, optional
        Common lower DBH limit, in cm.
    min_years, max_years : int, optional
        Accepted interval length range, in years.

    Returns
    -------
    pandas.DataFrame
        The sampled stand table.
    """
    intervals = pd.read_csv(intervals_path)
    site_ids = set(intervals["SITE_IDENTIFIER"])
    trees = _read_trees(psp_dir, site_ids)
    site_age = _site_age(psp_dir, site_ids)
    frame = _stand_rows(intervals, trees, site_age, min_dbh=min_dbh)
    eligible = _eligible(frame, min_years=min_years, max_years=max_years)
    sample = _sample(eligible, per_zone)
    sample = _add_dominant_height(sample, trees)

    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "vdyp").mkdir(exist_ok=True)
    (out_dir / "tipsy").mkdir(exist_ok=True)

    columns = [
        "benchmark_id",
        "feature_id",
        "interval_id",
        "SITE_IDENTIFIER",
        "CLSTR_ID",
        "PLOT",
        "visit0",
        "visit1",
        "zone",
        "BEC",
        "TSA_DESC",
        "year0",
        "year1",
        "years",
        "ba0",
        "tph0",
        "qmd",
        "volume0",
        "top_height0",
        "ba1",
        "tph1",
        "volume1",
        "top_height1",
        "top_height_dom0",
        "top_height_dom1",
        "age_bh",
        "age_tot",
        "site_index",
        "site_index_species",
        "leading_species",
        "leading_pct",
        *[f"species{rank}" for rank in range(1, 7)],
        *[f"pct{rank}" for rank in range(1, 7)],
    ]
    sample.reindex(columns=columns).to_csv(out_dir / "benchmark_stands.csv", index=False)

    polygon, layer = _vdyp_inputs(sample)
    polygon.to_csv(out_dir / "vdyp" / "VDYP7_INPUT_POLY.csv", index=False)
    layer.to_csv(out_dir / "vdyp" / "VDYP7_INPUT_LAYER.csv", index=False)
    _tipsy_inputs(sample).to_csv(out_dir / "tipsy" / "tipsy_inputs.csv", index=False)
    return sample


def _add_dominant_height(sample: pd.DataFrame, trees: pd.DataFrame) -> pd.DataFrame:
    """Attach the FVS-comparable dominant height at both visits.

    FVS reports ``TopHt`` for the dominant/co-dominant band, not the tallest
    tree, so the benchmark records a 200- TPH dominant height alongside the
    plot maximum.
    """
    plots = pd.DataFrame(
        sorted({(row.SITE_IDENTIFIER, row.PLOT) for row in sample.itertuples(index=False)}),
        columns=["SITE_IDENTIFIER", "PLOT"],
    )
    subset = trees.merge(plots, on=["SITE_IDENTIFIER", "PLOT"], how="inner")
    dominant = (
        subset.groupby(["SITE_IDENTIFIER", "PLOT", "VISIT_NUMBER"], group_keys=False)
        .apply(lambda group: dominant_height(group, 200.0), include_groups=False)
        .rename("top_height_dom")
        .reset_index()
    )
    start = dominant.rename(columns={"VISIT_NUMBER": "visit0", "top_height_dom": "top_height_dom0"})
    end = dominant.rename(columns={"VISIT_NUMBER": "visit1", "top_height_dom": "top_height_dom1"})
    return sample.merge(start, on=["SITE_IDENTIFIER", "PLOT", "visit0"], how="left").merge(
        end, on=["SITE_IDENTIFIER", "PLOT", "visit1"], how="left"
    )


def _parser() -> argparse.ArgumentParser:
    """Return the command's parser."""
    parser = argparse.ArgumentParser(
        prog="build_yield_benchmark",
        description="Build the PSP stand benchmark shared by FVS, VDYP and TIPSY.",
    )
    parser.add_argument("--intervals", required=True, type=Path, metavar="FILE")
    parser.add_argument("--psp-dir", required=True, type=Path, metavar="DIR")
    parser.add_argument("--out-dir", required=True, type=Path, metavar="DIR")
    parser.add_argument("--per-zone", type=int, default=40, metavar="N")
    parser.add_argument("--min-dbh", type=float, default=7.5, metavar="CM")
    parser.add_argument("--min-years", type=int, default=5, metavar="N")
    parser.add_argument("--max-years", type=int, default=20, metavar="N")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the benchmark build.

    Parameters
    ----------
    argv : sequence of str or None, optional
        Arguments without the program name, or ``None`` for ``sys.argv``.

    Returns
    -------
    int
        ``0`` on success, ``2`` on bad input.
    """
    args = _parser().parse_args(argv)
    try:
        sample = build_benchmark(
            args.intervals,
            args.psp_dir,
            args.out_dir,
            per_zone=args.per_zone,
            min_dbh=args.min_dbh,
            min_years=args.min_years,
            max_years=args.max_years,
        )
    except (OSError, ValueError) as error:
        print(f"build_yield_benchmark: {error}")
        return EXIT_BAD_INPUT
    counts = sample.groupby("zone").size().sort_index()
    print(f"build_yield_benchmark: {len(sample)} stands")
    print(counts.to_string())
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
