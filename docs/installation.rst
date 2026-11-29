Installing
==========

The BC variant is Fortran. There are two ways to get it, and the first is the one to try.

From PyPI
---------

.. code-block:: console

   $ pip install "fresh-fvsbc[fvs]"


That is the whole install. The `fvs` extra pulls **`fresh-fvsbc-pyfvs`**, which is the BC variant
itself: a self-contained wheel with `libgfortran` bundled inside it by `auditwheel repair`. **Nothing
else has to be installed** — no gfortran, no meson, no patch sets — and the extension loads the bundled
library through its patched `RPATH`.

The wheels are **Linux x86_64, glibc 2.28 or later**: RHEL 8+, Ubuntu 20.04+, Debian 10+, and every
current cluster. `ldd --version` on the machine answers whether it will run there. One wheel is
published per Python from 3.10 to 3.13.

.. note::

   **Do not install upstream ``pyfvs`` in the same environment.** The fork installs the same
   ``pyfvs`` import package under a different distribution name, ``fresh-fvsbc-pyfvs``, so that the
   two cannot be confused; pip will not stop you from installing both, and whichever wins the import
   is the one you get.

From source
-----------

If there is no wheel for your platform, the build recipe is ADR 0004, ADR 0006, and ADR 0013: clone the pinned
fork, apply the patch sets listed below, and build. It needs `gfortran`, `meson`, `ninja` and `patchelf`, and it
takes a few minutes:

.. code-block:: console

   $ git clone https://github.com/UBC-FRESH/PyFVS.git
   $ git -C PyFVS checkout e95172b
   $ git -C PyFVS submodule update --init --recursive
   $ gunzip -c notes/reference/pyfvs-patchset.diff.gz  | git -C PyFVS apply -
   $ gunzip -c notes/reference/fvsbc-patchset.diff.gz   | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w2-subzones.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w3-habtyp-boundary.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w2-five-zone.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w4-sbps-small-tree.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w5-bwbs-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w6-sbs-large-tree.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w7-sbps-large-tree.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w8-cwh-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w9-mh-cdf-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w10-mh-cdf-own-dg.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w11-cwh-height.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w12-sbs-bamax.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w13-pp-bamax.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w14-pp-site-series.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w15-ms-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w16-essf-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w17-pp-v3.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w18-sbs-bl-dg.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w21-cwh-small-joint.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w22-sbs-bl-density.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w28-sbsmc2-stem-shape.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w30-cdf-high-ba-mort.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w38-cdf-qmd-ramp.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/w37-cw-engine-dgm.patch.gz | git -C PyFVS/fvs apply -
   $ gunzip -c notes/reference/calibration/d9-mpb-bc.patch.gz | git -C PyFVS/fvs apply -
   $ SETUPTOOLS_SCM_PRETEND_VERSION=0.4.18 pip install --no-build-isolation ./PyFVS \
       --config-settings=setup-args="-Dfvsvariants=bc"
   $ pip install fresh-fvsbc

The third patch adds the 19 W2.3 subzones and their provisional defaults. Without it the variant still
builds, but those codes fall back to ``ICHmw2/01``; ``run_case`` refuses that fallback rather than
returning a plausible run. The fourth fixes the ``KAM`` + ``MS`` boundary collision that made
``MSxk1`` resolve as ``MSmm``. The remaining patches add the five-zone prototype, the SBPS small-tree
height branch, the BWBS V3 growth and mortality tables, SBS large-tree growth, CWH/MH/CDF on the V3
path, CWH height growth, SBS per-subzone maximum basal area, PP caps and site series, MS/ESSF/PP on
the V3 path, the SBS BL refits, the CWH and SBS BL density responses, the SBSmc2 stem-shape term, the
CDF high-BA mortality interaction, the CDF QMD mortality ramp (W38), the CW engine height–diameter
form (W37), and the mountain pine beetle BC adjustments (D9).

The patched wheel is versioned ``0.4.18`` and is the ``fvs`` extra for ``fresh-fvsbc 1.0.0``. All 11
forested BC zones run on the V3 path; zone bundles ship for CWH, SBS, MH, CDF and PP, subzone bundles
for SBSmc2, SBSmw, SBSwk2 and SBSdw1, and the other zones run engine-only. **Every support cell is tier
C**: the bundles have held-out evidence, but no independent A/B review has been signed. The full
zone/subzone table, metrics and withdrawals are in ``notes/reference/calibration-matrix.md``, and the
release limits are in ``notes/reference/release-1.0.0.md``. CMA is out of scope by decision.


What you get
------------

.. code-block:: console

   $ python -c "import pyfvs; print(pyfvs.list_variants())"
   {'BC': {'lib': 'pyfvs.fvsbc', 'status': 'OK'}}
   $ fresh-fvsbc population.json --directory run --species FD --tree-age 21 ...


If `list_variants()` reports anything but `OK` for `BC`, the build did not produce the variant and no
run will work. That is the first thing to check, and `notes/reference/fvsbc-smoke-run.md` is a worked
example.

Bundles that ship with the package
----------------------------------

The banked calibration bundles are installed with the wrapper, so a run does not need the repository:

.. code-block:: python

   >>> from fresh_fvsbc import DEFAULT_BUNDLES, load_default_bundle
   >>> DEFAULT_BUNDLES
   ('bwbs-v3', 'cdf-v3', 'cwh-v3', 'mh-v3', 'pp-v3', 'sbs-v3',
    'sbsmc2-v3', 'sbsmw-v3', 'sbswk2-v3', 'sbsdw1-v3', 'recruitment-bc-v1')
   >>> bundle = load_default_bundle("cwh-v3")
   >>> [keyword.name for keyword in bundle.render()][:2]
   ['BAIMULT', 'BAIMULT']

``recruitment-bc-v1`` carries no keywords; it carries the ``ESTAB`` model:

.. code-block:: python

   >>> recruitment = load_default_bundle("recruitment-bc-v1")
   >>> recruitment.ingrowth.scale
   0.4
   >>> block = recruitment.ingrowth_keyword(bec="CWHvm1/01", years=10, ba=45.0, cycles=2)

Insert that block before ``PROCESS``. The model establishes trees from cycle 2 onward; a single-cycle
run does not use it.
