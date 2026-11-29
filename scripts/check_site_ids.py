#!/usr/bin/env python3
"""Reject BC PSP site identifiers in tracked text files."""

from __future__ import annotations

import argparse
import re
import subprocess
from collections.abc import Sequence
from pathlib import Path

PATTERN = re.compile(r"\b4\d{6}\b")
EXTENSIONS = frozenset({".md", ".rst", ".py", ".txt", ".json", ".csv", ".yml", ".yaml", ".toml"})
SKIP = ("web/static/vendor", ".git", "tmp", "_build", ".venv", "node_modules")


def tracked_files(root: Path) -> list[Path]:
    """Return tracked text files, excluding vendored and generated trees.

    Parameters
    ----------
    root : Path
        Repository root to inspect.

    Returns
    -------
    list of Path
        Text files that should be audited.
    """
    try:
        names = subprocess.check_output(
            ["git", "-c", "safe.directory=*", "-C", str(root), "ls-files"],
            text=True,
            stderr=subprocess.DEVNULL,
        ).splitlines()
    except (OSError, subprocess.CalledProcessError):
        names = [str(path.relative_to(root)) for path in root.rglob("*") if path.is_file()]
    files: list[Path] = []
    for name in names:
        if any(part in name for part in SKIP):
            continue
        path = root / name
        if path.suffix.lower() in EXTENSIONS:
            files.append(path)
    return files


def find_violations(root: Path) -> list[tuple[Path, int, str]]:
    """Return (path, line, match) for every site-identifier-like number.

    Parameters
    ----------
    root : Path
        Repository root to inspect.

    Returns
    -------
    list of tuple
        ``(path, line_number, matched_number)`` for each violation.
    """
    violations: list[tuple[Path, int, str]] = []
    for path in tracked_files(root):
        try:
            text = path.read_text(encoding="utf-8")
        except (OSError, UnicodeDecodeError):
            continue
        for number, line in enumerate(text.splitlines(), start=1):
            match = PATTERN.search(line)
            if match:
                violations.append((path, number, match.group(0)))
    return violations


def main(argv: Sequence[str] | None = None) -> int:
    """Run the audit and return a non-zero code when a site id is found.

    Parameters
    ----------
    argv : sequence of str or None, optional
        Arguments without the program name, or ``None`` for ``sys.argv``.

    Returns
    -------
    int
        ``0`` when clean, ``1`` when a violation is found.
    """
    parser = argparse.ArgumentParser(prog="check_site_ids")
    parser.add_argument("--root", type=Path, default=Path.cwd())
    args = parser.parse_args(argv)
    violations = find_violations(args.root)
    if not violations:
        print("check_site_ids: no PSP site identifiers in tracked text files")
        return 0
    for path, number, match in violations:
        print(f"{path}:{number}: {match}")
    print(f"check_site_ids: {len(violations)} violation(s)")
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
