fresh-fvsbc
===========

fresh-fvsbc is a Python wrapper for the BC variant of the Forest Vegetation Simulator. It builds the FVSbc variant from a pinned fork of PyFVS and exposes BC keywords, species and BEC handling, and tidy simulation I/O.

This site is the RTFM surface for the project. Agents read the relevant page before
they act, and cite it in their reports. Start with the repository's ``AGENTS.md`` and
``ROADMAP.md``, and add guides, reference contracts, and agent protocols here as the
project grows.

Current release
---------------

This site documents ``fresh-fvsbc`` |release| on engine ``fresh-fvsbc-pyfvs 0.4.18``.
All 11 forested BC zones run on the V3 path. **Every support cell is tier C**: the
bundles have held-out evidence, but no independent A/B review has been signed. The
zone/subzone table is ``notes/reference/calibration-matrix.md``.

.. toctree::
   :maxdepth: 2
   :caption: Guides

   installation
   usage
   guides/calibration-workflow

.. toctree::
   :maxdepth: 2
   :caption: Reference

   reference/index

.. toctree::
   :maxdepth: 2
   :caption: API

   api/index

.. toctree::
   :maxdepth: 2
   :caption: Agent protocols

   agents/index
