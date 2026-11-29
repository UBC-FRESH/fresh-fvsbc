"""Sphinx configuration for FVS-BC."""

import re
import sys
from importlib.metadata import PackageNotFoundError
from importlib.metadata import version as package_version
from pathlib import Path

project = "FVS-BC"
author = "UBC-FRESH"
copyright = "2026, UBC-FRESH"

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

extensions: list[str] = [
    "sphinx.ext.autodoc",
    "sphinx.ext.napoleon",
    "sphinx.ext.viewcode",
]
exclude_patterns = ["_build", "Thumbs.db", ".DS_Store"]

autodoc_member_order = "bysource"
# Optional dependencies that autodoc must not require. The FreshForge provider
# is documented from a mock; the docs build installs only the core package.
autodoc_mock_imports = ["freshforge"]
napoleon_numpy_docstring = True
napoleon_google_docstring = False
napoleon_use_param = True
napoleon_use_rtype = False

ROOT = Path(__file__).resolve().parents[1]


def _release() -> str:
    """Return the package version from the source tree, falling back to metadata.

    The source checkout is authoritative: a stale installed distribution would
    otherwise pin the published docs to an old version.
    """
    init = ROOT / "src" / "fresh_fvsbc" / "__init__.py"
    if init.exists():
        match = re.search(r'__version__\s*=\s*"([^"]+)"', init.read_text(encoding="utf-8"))
        if match:
            return match.group(1)
    try:
        return package_version("fresh-fvsbc")
    except PackageNotFoundError:
        return "0+unknown"


release = _release()
version = ".".join(release.split(".")[:2])

html_theme = "sphinx_rtd_theme"
html_title = "FVS-BC"
html_extra_path = ["llms.txt"]
