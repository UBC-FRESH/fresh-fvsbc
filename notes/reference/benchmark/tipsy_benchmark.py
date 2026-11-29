#!/usr/bin/env python3
"""Query TIPSY yield tables for every stand in the cross-model benchmark.

TIPSY's runtime is a Windows batch product. On this server the licensed TIPSY
4.5 database is queried through ``fresh-tipsy``, the supported interoperability
layer, so the values come from the same TIPSY tables that BatchTIPSY Composer
reads.

Three TIPSY variants are recorded per stand:

``natural0``/``natural1``
    The table's default untreated run at the observed start and end age.
``planted0``/``planted1``
    The planted (``P``) table family, a managed-regime sensitivity.
``matched0``/``matched1``
    The untreated run whose projected TPH at the observed start age is closest
    to the observed TPH. TIPSY run blocks are establishment densities, so this
    is the only meaningful way to put a measured stand on a TIPSY run.

Run it with an environment that has ``fresh-tipsy`` on the path, for example::

    PYTHONPATH=/srv/shared-data/gep/ws4/fresh-tipsy/src \
    TIPSY_DATABASE=/path/to/tipsy/Database \
    python notes/reference/benchmark/tipsy_benchmark.py \
      --benchmark ~/workspace/bwbs-work/yield-benchmark/benchmark_stands.csv \
      --catalog /path/to/catalog/manifest.json \
      --out ~/workspace/bwbs-work/yield-benchmark/tipsy/tipsy_yield.csv
"""

from __future__ import annotations

import argparse
import csv
from collections.abc import Sequence
from pathlib import Path
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from fresh_tipsy.curves.engine import CurveEngine
    from fresh_tipsy.curves.models import CurvePoint

__all__ = ["COAST_ZONES", "SPECIES_MAP", "main", "tipsy_species"]

EXIT_OK: int = 0
EXIT_BAD_INPUT: int = 2

#: Zones where the coastal Douglas-fir and hemlock tables apply.
COAST_ZONES: frozenset[str] = frozenset({"CWH", "CDF"})

#: PSP species to TIPSY table species. Unsupported species are skipped.
SPECIES_MAP: dict[str, str] = {
    "PL": "PLI",
    "FD": "FDI",
    "CW": "CW",
    "HW": "HWI",
    "SW": "SW",
    "SE": "SW",
    "SB": "SW",
    "SX": "SW",
    "SS": "SS",
    "AT": "AT",
    "DR": "DR",
}

#: Coastal overrides for the split species.
COAST_OVERRIDES: dict[str, str] = {"FD": "FDC", "HW": "HWC"}

#: CurvePoint attribute for each compared metric.
POINT_FIELDS: dict[str, str] = {
    "ba": "basal_area_m2_ha",
    "tph": "stems_per_ha",
    "volume_merch": "volume_merch_m3_ha",
    "height_top": "height_top_m",
}


def tipsy_species(code: str, zone: str) -> str | None:
    """Return the TIPSY table species for a PSP species and BEC zone.

    Parameters
    ----------
    code : str
        PSP species code, upper case.
    zone : str
        BEC zone.

    Returns
    -------
    str or None
        A TIPSY species code, or ``None`` when the database has no table.
    """
    text = str(code).strip().upper()
    if zone in COAST_ZONES and text in COAST_OVERRIDES:
        return COAST_OVERRIDES[text]
    return SPECIES_MAP.get(text)


def _flatten(point: CurvePoint, prefix: str) -> dict[str, object]:
    """Return the metric columns for one curve point."""
    return {f"{prefix}_{key}": getattr(point, field) for key, field in POINT_FIELDS.items()} | {
        f"{prefix}_table": point.provenance.relative_path,
        f"{prefix}_status": "ok",
    }


def _query(
    engine: CurveEngine,
    species: str,
    site_index: float,
    age: float,
    pnc: str,
) -> dict[str, object]:
    """Return one TIPSY metric row, or an error record."""
    from fresh_tipsy.curves.errors import UnsupportedQueryError
    from fresh_tipsy.curves.models import CurveQuery

    try:
        point = engine.point(
            CurveQuery(species_code=species, site_index=site_index, age=age, pnc=pnc)
        )
    except (UnsupportedQueryError, ValueError) as error:
        return {"status": "error", "error": str(error)}
    return {
        "status": "ok",
        "error": "",
        "table": point.provenance.relative_path,
        **{key: getattr(point, field) for key, field in POINT_FIELDS.items()},
    }


def _match_density(
    engine: CurveEngine,
    species: str,
    site_index: float,
    age: float,
    target_tph: float,
) -> tuple[int, CurvePoint] | None:
    """Return the untreated run whose TPH at ``age`` is closest to the stand.

    Parameters
    ----------
    engine : CurveEngine
        Catalog-backed engine.
    species : str
        TIPSY species code.
    site_index : float
        Observed site index.
    age : float
        Observed total age at the start measurement.
    target_tph : float
        Observed live TPH at the start measurement.

    Returns
    -------
    tuple of (int, CurvePoint) or None
        The chosen initial density and its curve point, or ``None`` when no
        untreated block covers the age.
    """
    from fresh_tipsy.curves.errors import InterpolationError
    from fresh_tipsy.curves.interpolation import interpolate_block
    from fresh_tipsy.curves.metrics import build_curve_point
    from fresh_tipsy.curves.models import CurveQuery, QueryResult

    selection = engine.select_table(
        CurveQuery(species_code=species, site_index=site_index, pnc="N")
    )
    table = engine.load_table(selection)
    best: tuple[float, int, CurvePoint] | None = None
    for index, block in enumerate(table.blocks):
        if block.treatment is not None:
            continue
        try:
            row = interpolate_block(block, index, age)
            point = build_curve_point(QueryResult(selection, row))
        except (InterpolationError, ValueError):
            continue
        if point.stems_per_ha is None:
            continue
        gap = abs(point.stems_per_ha - target_tph)
        if best is None or gap < best[0]:
            best = (gap, block.marker.initial_density, point)
    if best is None:
        return None
    return best[1], best[2]


def _parser() -> argparse.ArgumentParser:
    """Return the command's parser."""
    parser = argparse.ArgumentParser(
        prog="tipsy_benchmark",
        description="Query TIPSY tables for the benchmark stands.",
    )
    parser.add_argument("--benchmark", required=True, type=Path, metavar="FILE")
    parser.add_argument("--catalog", required=True, type=Path, metavar="FILE")
    parser.add_argument("--source", required=True, type=Path, metavar="DIR")
    parser.add_argument("--out", required=True, type=Path, metavar="FILE")
    return parser


def main(argv: Sequence[str] | None = None) -> int:
    """Run the TIPSY extraction.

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
    from fresh_tipsy.curves.engine import CurveEngine
    from fresh_tipsy.curves.errors import UnsupportedQueryError
    from fresh_tipsy.curves.models import CurveQuery

    if not args.benchmark.exists():
        print(f"tipsy_benchmark: missing benchmark file {args.benchmark}")
        return EXIT_BAD_INPUT
    engine = CurveEngine.from_manifest(args.catalog, source_root=args.source)

    rows: list[dict[str, object]] = []
    with args.benchmark.open(newline="", encoding="utf-8") as handle:
        for stand in csv.DictReader(handle):
            zone = stand["zone"]
            zone_species = tipsy_species(stand["leading_species"], zone)
            age0 = float(stand["age_tot"])
            age1 = age0 + float(stand["years"])
            site_index = float(stand["site_index"])
            record: dict[str, object] = {
                "benchmark_id": stand["benchmark_id"],
                "feature_id": stand["feature_id"],
                "zone": zone,
                "tipsy_species": zone_species or "",
                "query_age0": round(age0, 1),
                "query_age1": round(age1, 1),
                "query_site_index": site_index,
            }
            if zone_species is None:
                record["status"] = "unsupported_species"
                record["error"] = stand["leading_species"]
            else:
                for pnc, prefix in (("N", "natural"), ("P", "planted")):
                    for label, age in (("0", age0), ("1", age1)):
                        result = _query(engine, zone_species, site_index, age, pnc)
                        for key, value in result.items():
                            record[f"{prefix}{label}_{key}"] = value
                record["matched_status"] = "no_block"
                record["matched_initial_density"] = ""
                try:
                    matched = _match_density(
                        engine, zone_species, site_index, age0, float(stand["tph0"])
                    )
                except (UnsupportedQueryError, ValueError) as error:
                    matched = None
                    record["matched_status"] = "error"
                    record["matched_error"] = str(error)
                if matched is not None:
                    density, point0 = matched
                    record["matched_status"] = "ok"
                    record["matched_initial_density"] = density
                    record.update(_flatten(point0, "matched0"))
                    try:
                        point1 = engine.point(
                            CurveQuery(
                                species_code=zone_species,
                                site_index=site_index,
                                age=age1,
                                pnc="N",
                                initial_density=density,
                            )
                        )
                        record.update(_flatten(point1, "matched1"))
                    except (UnsupportedQueryError, ValueError) as error:
                        record["matched1_status"] = "error"
                        record["matched1_error"] = str(error)
            rows.append(record)

    args.out.parent.mkdir(parents=True, exist_ok=True)
    columns: list[str] = []
    for row in rows:
        for key in row:
            if key not in columns:
                columns.append(key)
    with args.out.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)
    ok = sum(1 for row in rows if row.get("matched1_status") == "ok")
    print(f"tipsy_benchmark: {len(rows)} stands, {ok} density-matched queries resolved")
    return EXIT_OK


if __name__ == "__main__":
    raise SystemExit(main())
