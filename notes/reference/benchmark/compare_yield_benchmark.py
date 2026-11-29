#!/usr/bin/env python3
"""Compare FVS-BC, VDYP and TIPSY on the shared PSP stand benchmark.

Reads the benchmark table produced by :mod:`build_yield_benchmark`, runs the
shipped FVS engine on each stand's measured tree list (common 7.5 cm DBH
denominator), and joins the VDYP forward yield table and the TIPSY table
queries.

Two questions are reported separately, because each model initialises its own
year-zero stand from the same inputs:

* **end state** — error in BA, TPH, volume and top height at the second
  measurement; and
* **change** — error in the interval change, which isolates growth and
  mortality from each model's initial-condition handling.

Run it with the calibration virtual environment::

    python notes/reference/benchmark/compare_yield_benchmark.py \
      --benchmark ~/workspace/bwbs-work/yield-benchmark/benchmark_stands.csv \
      --intervals ~/workspace/bwbs-work/calib/intervals.csv \
      --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
      --vdyp ~/workspace/bwbs-work/yield-benchmark/vdyp/vdyp_yield.csv \
      --tipsy ~/workspace/bwbs-work/yield-benchmark/tipsy/tipsy_yield.csv \
      --out-dir ~/workspace/bwbs-work/yield-benchmark
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

import numpy as np
import pandas as pd
from build_yield_benchmark import _read_trees

from fresh_fvsbc.backtest import keywords_for, psp_tree_records, summary_for_year
from fresh_fvsbc.keywords import Keyword
from fresh_fvsbc.run import run_case

__all__ = ["compare", "main", "summarise_model"]

EXIT_OK: int = 0
EXIT_BAD_INPUT: int = 2

METRICS: tuple[str, ...] = ("ba", "tph", "volume", "top_height")

#: VDYP columns that carry the compared metrics.
VDYP_COLUMNS: dict[str, str] = {
    "ba": "PRJ_BA",
    "tph": "PRJ_TPH",
    "volume": "PRJ_VOL_CU",
    "top_height": "PRJ_DOM_HT",
}

#: TIPSY result fields that carry the compared metrics.
TIPSY_FIELDS: dict[str, str] = {
    "ba": "ba",
    "tph": "tph",
    "volume": "volume_merch",
    "top_height": "height_top",
}


def _keywords_for_stand(
    interval: dict[str, object], stand: dict[str, object]
) -> tuple[Keyword, ...]:
    """Return the interval keywords with the stand's own site index and species.

    The calibration probe uses a fixed ``SITECODE FD 20`` placeholder. A
    three-way comparison must give every model the same inputs, so this swaps in
    the observed leading species and site index.
    """
    species = str(stand["leading_species"]).strip().upper()
    site_index = f"{float(stand['site_index']):.0f}"
    return tuple(
        Keyword("SITECODE", (species, site_index)) if keyword.name == "SITECODE" else keyword
        for keyword in keywords_for(interval)
    )


def _fvs_rows(
    stands: pd.DataFrame,
    trees: pd.DataFrame,
    directory: Path,
) -> pd.DataFrame:
    """Run FVS on each benchmark stand and return the predicted metric rows."""
    rows: list[dict[str, object]] = []
    for stand in stands.to_dict("records"):
        interval = {
            "SITE_IDENTIFIER": stand["SITE_IDENTIFIER"],
            "CLSTR_ID": stand["CLSTR_ID"],
            "PLOT": stand["PLOT"],
            "visit0": stand["visit0"],
            "BEC": stand["BEC"],
            "TSA_DESC": stand["TSA_DESC"],
            "interval_id": stand["interval_id"],
            "year0": stand["year0"],
            "year1": stand["year1"],
            "years": stand["years"],
            "ba0": stand["ba0"],
            "tph0": stand["tph0"],
        }
        records, _skipped = psp_tree_records(trees, interval, tree_age=float(stand["age_bh"]))
        if not records:
            rows.append({"benchmark_id": stand["benchmark_id"], "fvs_status": "no_trees"})
            continue
        run_dir = directory / str(stand["benchmark_id"])
        database = run_dir / "FVSOut.db"
        try:
            if not database.exists():
                run_case(records, _keywords_for_stand(interval, stand), directory=run_dir)
            start = summary_for_year(database, int(stand["year0"]))
            end = summary_for_year(database, int(stand["year1"]))
        except Exception as error:  # one bad stand must not stop the run
            rows.append({"benchmark_id": stand["benchmark_id"], "fvs_status": str(error)})
            continue
        rows.append(
            {
                "benchmark_id": stand["benchmark_id"],
                "fvs_status": "ok",
                **{f"fvs_{metric}": start[metric] for metric in METRICS},
                **{f"fvs_end_{metric}": end[metric] for metric in METRICS},
            }
        )
    return pd.DataFrame(rows)


def _vdyp_rows(vdyp: pd.DataFrame, stands: pd.DataFrame) -> pd.DataFrame:
    """Select the VDYP reference and forward rows for each stand."""
    mode = vdyp["PRJ_MODE"].astype(str).str.strip().str.lower()
    vdyp = vdyp.copy()
    vdyp["FEATURE_ID"] = vdyp["FEATURE_ID"].astype(str)
    vdyp["PROJECTION_YEAR"] = vdyp["PROJECTION_YEAR"].astype(int)
    frames: list[pd.DataFrame] = []
    for label, selected, year_column in (
        ("vdyp", mode.isin({"ref", "reference"}), "year0"),
        ("vdyp_end", mode.isin({"frwd", "forward"}), "year1"),
    ):
        rows = stands[["benchmark_id", "feature_id", year_column]].copy()
        rows["feature_id"] = rows["feature_id"].astype(str)
        rows[year_column] = rows[year_column].astype(int)
        merged = rows.merge(
            vdyp[selected],
            left_on=["feature_id", year_column],
            right_on=["FEATURE_ID", "PROJECTION_YEAR"],
            how="left",
        )
        frame = pd.DataFrame(
            {
                "benchmark_id": merged["benchmark_id"],
                f"{label}_status": np.where(merged["PRJ_BA"].isna(), "no_year_row", "ok"),
            }
        )
        for metric, column in VDYP_COLUMNS.items():
            frame[f"{label}_{metric}"] = merged[column].to_numpy()
        frames.append(frame)
    return frames[0].merge(frames[1], on="benchmark_id", how="outer")


def summarise_model(frame: pd.DataFrame, prefix: str) -> pd.DataFrame:
    """Return end-state and change bias/MAE per zone for one model.

    Parameters
    ----------
    frame : pandas.DataFrame
        The joined comparison rows.
    prefix : str
        Model prefix, such as ``fvs``, ``vdyp`` or ``tipsy``.

    Returns
    -------
    pandas.DataFrame
        One row per zone with ``n``, bias and MAE for the end state and for the
        interval change.
    """
    records: list[dict[str, object]] = []
    for zone, group in frame.groupby("zone", sort=True):
        record: dict[str, object] = {"model": prefix, "zone": zone}
        for metric in METRICS:
            observed_end = group[f"observed_{metric}"]
            predicted_end = group[f"{prefix}_end_{metric}"]
            observed_delta = group[f"observed_delta_{metric}"]
            predicted_delta = group[f"{prefix}_delta_{metric}"]
            end_mask = predicted_end.notna() & observed_end.notna()
            delta_mask = predicted_delta.notna() & observed_delta.notna()
            record["n"] = int(end_mask.sum())
            record[f"bias_{metric}"] = (
                float((predicted_end[end_mask] - observed_end[end_mask]).mean())
                if end_mask.any()
                else np.nan
            )
            record[f"mae_{metric}"] = (
                float((predicted_end[end_mask] - observed_end[end_mask]).abs().mean())
                if end_mask.any()
                else np.nan
            )
            record[f"bias_delta_{metric}"] = (
                float((predicted_delta[delta_mask] - observed_delta[delta_mask]).mean())
                if delta_mask.any()
                else np.nan
            )
            record[f"mae_delta_{metric}"] = (
                float((predicted_delta[delta_mask] - observed_delta[delta_mask]).abs().mean())
                if delta_mask.any()
                else np.nan
            )
        records.append(record)
    return pd.DataFrame(records)


def compare(
    benchmark: Path,
    intervals: Path,
    psp_dir: Path,
    vdyp: Path,
    tipsy: Path,
    out_dir: Path,
) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Build the per-stand comparison and the per-zone summary.

    Parameters
    ----------
    benchmark : Path
        ``benchmark_stands.csv``.
    intervals : Path
        The calibration interval table.
    psp_dir : Path
        The FAIB PSP directory.
    vdyp : Path
        ``vdyp_yield.csv`` from the forward projection.
    tipsy : Path
        ``tipsy_yield.csv`` from the TIPSY table queries.
    out_dir : Path
        Where the comparison outputs are written.

    Returns
    -------
    tuple of (pandas.DataFrame, pandas.DataFrame)
        The per-stand rows and the per-zone summary.
    """
    stands = pd.read_csv(benchmark)
    tree_sites = set(pd.read_csv(intervals, usecols=["SITE_IDENTIFIER"])["SITE_IDENTIFIER"])
    trees = _read_trees(psp_dir, tree_sites)
    trees = trees[trees["DBH"] >= 7.5]

    out_dir.mkdir(parents=True, exist_ok=True)
    fvs = _fvs_rows(stands, trees, out_dir / "fvs_runs_fair")
    vdyp_rows = _vdyp_rows(pd.read_csv(vdyp, low_memory=False), stands)
    tipsy_rows = pd.read_csv(tipsy)

    tipsy_columns = ["benchmark_id", "tipsy_species", "matched_initial_density"]
    for label in ("natural0", "natural1", "matched0", "matched1"):
        for field in ("status", "table", *TIPSY_FIELDS.values()):
            tipsy_columns.append(f"{label}_{field}")
    frame = (
        stands.merge(fvs, on="benchmark_id", how="left")
        .merge(vdyp_rows, on="benchmark_id", how="left")
        .merge(tipsy_rows[tipsy_columns], on="benchmark_id", how="left")
    )
    for metric, field in TIPSY_FIELDS.items():
        frame[f"tipsy_{metric}"] = frame[f"matched0_{field}"]
        frame[f"tipsy_end_{metric}"] = frame[f"matched1_{field}"]
        frame[f"tipsy_natural_{metric}"] = frame[f"natural0_{field}"]
        frame[f"tipsy_natural_end_{metric}"] = frame[f"natural1_{field}"]
        frame[f"observed_{metric}"] = frame[f"{metric}1"]
        frame[f"observed_delta_{metric}"] = frame[f"{metric}1"] - frame[f"{metric}0"]
        for prefix in ("fvs", "vdyp", "tipsy"):
            frame[f"{prefix}_delta_{metric}"] = (
                frame[f"{prefix}_end_{metric}"] - frame[f"{prefix}_{metric}"]
            )

    # FVS reports TopHt for the dominant band, so compare like with like and
    # keep the plot maximum as ``top_height_max`` for reference.
    frame["top_height_max"] = frame["top_height1"]
    frame["observed_top_height"] = frame["top_height_dom1"]
    frame["observed_delta_top_height"] = frame["top_height_dom1"] - frame["top_height_dom0"]

    summary = pd.concat(
        [summarise_model(frame, prefix) for prefix in ("fvs", "vdyp", "tipsy")],
        ignore_index=True,
    )
    frame.to_csv(out_dir / "yield_comparison.csv", index=False)
    summary.to_csv(out_dir / "yield_comparison_summary.csv", index=False)
    return frame, summary


def _parser() -> argparse.ArgumentParser:
    """Return the command's parser."""
    parser = argparse.ArgumentParser(
        prog="compare_yield_benchmark",
        description="Compare FVS, VDYP and TIPSY on the PSP stand benchmark.",
    )
    parser.add_argument("--benchmark", required=True, type=Path, metavar="FILE")
    parser.add_argument("--intervals", required=True, type=Path, metavar="FILE")
    parser.add_argument("--psp-dir", required=True, type=Path, metavar="DIR")
    parser.add_argument("--vdyp", required=True, type=Path, metavar="FILE")
    parser.add_argument("--tipsy", required=True, type=Path, metavar="FILE")
    parser.add_argument("--out-dir", required=True, type=Path, metavar="DIR")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the comparison.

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
        frame, summary = compare(
            args.benchmark,
            args.intervals,
            args.psp_dir,
            args.vdyp,
            args.tipsy,
            args.out_dir,
        )
    except (OSError, ValueError) as error:
        print(f"compare_yield_benchmark: {error}")
        return EXIT_BAD_INPUT
    pivot = summary.pivot(index="zone", columns="model", values=["mae_ba", "mae_delta_ba"])
    print(f"compare_yield_benchmark: {len(frame)} stands")
    print(pivot.round(2).to_string())
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
