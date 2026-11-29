"""The repository must not track BC PSP site identifiers."""

from __future__ import annotations

from pathlib import Path

from check_site_ids import find_violations, main

ROOT = Path(__file__).resolve().parents[1]


def test_tracked_text_files_have_no_psp_site_ids() -> None:
    """Historical notes use anonymized tokens, not raw site numbers."""
    assert find_violations(ROOT) == []


def test_check_site_ids_cli_reports_a_clean_repository(
    capsys: object,
) -> None:
    """The clean audit prints and returns success."""
    assert main(["--root", str(ROOT)]) == 0


def test_check_site_ids_rejects_a_raw_number(tmp_path: Path, capsys: object) -> None:
    """A raw site number is reported and exits non-zero."""
    number = 4_000_000 + 1234
    (tmp_path / "note.md").write_text(f"site {number}\n", encoding="utf-8")
    assert main(["--root", str(tmp_path)]) == 1
    assert find_violations(tmp_path)


def test_check_site_ids_skips_vendored_files(tmp_path: Path) -> None:
    """Third-party bundles are not scanned."""
    vendor = tmp_path / "web/static/vendor"
    vendor.mkdir(parents=True)
    number = 4_000_000 + 1234
    (vendor / "bundle.md").write_text(f"{number}\n", encoding="utf-8")
    assert find_violations(tmp_path) == []
