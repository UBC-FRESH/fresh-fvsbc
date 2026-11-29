#!/usr/bin/env python3
"""Test which observed top-height definition FVS's ``TopHt`` actually matches.

FVS reports ``TopHt`` from its own tree list. The calibration backtest compares
it with the tallest measured tree in the PSP plot, which is a different
estimator. This script builds several observed definitions from the same tree
lists and measures year-zero and end-state bias against each, so the
definitional part of the reported top-height bias can be separated from real
height-growth error.

Definitions, all on live trees with ``DBH >= 7.5`` cm and weighted by
``PHF_TREE``:

``max``
    The tallest measured tree.
``top40``, ``top100``, ``top200``
    Mean height of the tallest 40, 100 and 200 trees per hectare.
``lorey``
    Basal-area-weighted mean height of every tree.
``dom10``
    Mean height of trees at or above the 90th percentile DBH.

Run it with the calibration virtual environment::

    PYTHONPATH=notes/reference/benchmark:src \
    python notes/reference/benchmark/top_height_definitions.py \
      --benchmark ~/workspace/bwbs-work/yield-benchmark/benchmark_stands.csv \
      --psp-dir /srv/shared-data/gep/ws4/tmp/inv01-data/psp \
      --runs ~/workspace/bwbs-work/yield-benchmark/fvs_runs_fair \
      --out ~/workspace/bwbs-work/yield-benchmark/top_height_definitions.csv
"""

from __future__ import annotations

import argparse
from collections.abc import Sequence
from pathlib import Path

import pandas as pd
from build_yield_benchmark import _read_trees

from fresh_fvsbc.backtest import summary_for_year

__all__ = ["DEFINITIONS", "compute_definitions", "main"]

EXIT_OK: int = 0
EXIT_BAD_INPUT: int = 2

#: Definitions compared, in report order.
DEFINITIONS: tuple[str, ...] = ("max", "top40", "top100", "top200", "lorey", "dom10")


def _weighted_mean(values: pd.Series, weights: pd.Series) -> float:
    """Return a weighted mean, or NaN when the weights sum to zero."""
    total = float(weights.sum())
    if total <= 0:
        return float("nan")
    return float((values * weights).sum() / total)


def _top_n_height(trees: pd.DataFrame, count: float) -> float:
    """Return the PHF-weighted mean height of the tallest ``count`` trees per ha."""
    ordered = trees.sort_values("HEIGHT", ascending=False)
    cumulative = ordered["phf"].cumsum()
    selected = ordered[cumulative <= count]
    if selected.empty:
        selected = ordered.head(1)
    return _weighted_mean(selected["HEIGHT"], selected["phf"])


def compute_definitions(trees: pd.DataFrame) -> dict[str, float]:
    """Return every observed top-height definition for one plot visit.

    Parameters
    ----------
    trees : pandas.DataFrame
        Live trees for one plot visit, with ``HEIGHT``, ``phf``, ``ba`` and
        ``DBH``.

    Returns
    -------
    dict
        One value per entry in :data:`DEFINITIONS`, plus ``tph``.
    """
    live = trees.dropna(subset=["HEIGHT", "DBH"])
    if live.empty:
        return dict.fromkeys(DEFINITIONS) | {"tph": 0.0}
    threshold = live["DBH"].quantile(0.9)
    dominant = live[live["DBH"] >= threshold]
    return {
        "max": float(live["HEIGHT"].max()),
        "top40": _top_n_height(live, 40.0),
        "top100": _top_n_height(live, 100.0),
        "top200": _top_n_height(live, 200.0),
        "lorey": _weighted_mean(live["HEIGHT"], live["ba"]),
        "dom10": _weighted_mean(dominant["HEIGHT"], dominant["phf"]),
        "tph": float(live["phf"].sum()),
    }


def _stand_rows(stands: pd.DataFrame, trees: pd.DataFrame) -> pd.DataFrame:
    """Build one row per stand and visit with every observed definition."""
    rows: list[dict[str, object]] = []
    for stand in stands.to_dict("records"):
        for label, visit in (("0", stand["visit0"]), ("1", stand["visit1"])):
            subset = trees[
                (trees["SITE_IDENTIFIER"] == stand["SITE_IDENTIFIER"])
                & (trees["PLOT"] == stand["PLOT"])
                & (trees["VISIT_NUMBER"] == visit)
            ]
            row: dict[str, object] = {
                "benchmark_id": stand["benchmark_id"],
                "zone": stand["zone"],
                "visit": label,
            }
            row.update(compute_definitions(subset))
            rows.append(row)
    return pd.DataFrame(rows)


def _fvs_top_height(runs: Path, benchmark_id: str, year: int) -> float:
    """Return FVS's ``TopHt`` for one run and year."""
    database = runs / benchmark_id / "FVSOut.db"
    if not database.exists():
        return float("nan")
    return summary_for_year(database, year)["top_height"]


def _parser() -> argparse.ArgumentParser:
    """Return the command's parser."""
    parser = argparse.ArgumentParser(
        prog="top_height_definitions",
        description="Compare observed top-height definitions with FVS TopHt.",
    )
    parser.add_argument("--benchmark", required=True, type=Path, metavar="FILE")
    parser.add_argument("--psp-dir", required=True, type=Path, metavar="DIR")
    parser.add_argument("--runs", required=True, type=Path, metavar="DIR")
    parser.add_argument("--out", required=True, type=Path, metavar="FILE")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the definition comparison.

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
    stands = pd.read_csv(args.benchmark)
    site_ids = set(stands["SITE_IDENTIFIER"])
    trees = _read_trees(args.psp_dir, site_ids)
    trees = trees[trees["DBH"] >= 7.5]
    frame = _stand_rows(stands, trees)

    years = stands.set_index("benchmark_id")[["year0", "year1"]]
    for stand in stands.to_dict("records"):
        identifier = str(stand["benchmark_id"])
        mask = frame["benchmark_id"] == identifier
        frame.loc[mask & (frame["visit"] == "0"), "fvs_top_height"] = _fvs_top_height(
            args.runs, identifier, int(years.loc[identifier, "year0"])
        )
        frame.loc[mask & (frame["visit"] == "1"), "fvs_top_height"] = _fvs_top_height(
            args.runs, identifier, int(years.loc[identifier, "year1"])
        )

    args.out.parent.mkdir(parents=True, exist_ok=True)
    frame.to_csv(args.out, index=False)

    start = frame[frame["visit"] == "0"]
    end = frame[frame["visit"] == "1"]
    print(f"top_height_definitions: {len(stands)} stands, {len(frame)} visits")
    print("\nYear-zero bias (FVS - observed), pooled:")
    for definition in DEFINITIONS:
        mask = start[definition].notna() & start["fvs_top_height"].notna()
        bias = (start.loc[mask, "fvs_top_height"] - start.loc[mask, definition]).mean()
        mae = (start.loc[mask, "fvs_top_height"] - start.loc[mask, definition]).abs().mean()
        print(f"  {definition:7s} bias {bias:+.2f}  mae {mae:.2f}  (n={int(mask.sum())})")
    print("\nEnd-state MAE (FVS - observed), pooled:")
    for definition in DEFINITIONS:
        mask = end[definition].notna() & end["fvs_top_height"].notna()
        mae = (end.loc[mask, "fvs_top_height"] - end.loc[mask, definition]).abs().mean()
        print(f"  {definition:7s} mae {mae:.2f}  (n={int(mask.sum())})")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
