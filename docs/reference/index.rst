Reference
=========

This section is the source of truth for what ``fresh-fvsbc`` ships, what it
claims, and what a caller may rely on. It is grouped into four parts:

* **Model and calibration** — the support status, the release history, and the
  independent yield benchmark.
* **Data contracts** — what the inputs and outputs must look like.
* **Calibration contracts** — the dataset, the bundle, and the mortality model.
* **Runtime surfaces** — the optional browser UI.

Model and calibration
---------------------

Start with the calibration status when you need to know whether a zone is
supported and what evidence backs it, and with the release history when you
need the engine version that produced a result.

.. toctree::
   :maxdepth: 1

   calibration-status
   release-history
   yield-benchmark

Data contracts
--------------

.. toctree::
   :maxdepth: 1

   tree-list
   keywords
   outputs
   table-recipes
   provenance
   nemora-ingest

Calibration contracts
---------------------

.. toctree::
   :maxdepth: 1

   calibration-data
   calibration-bundle
   mortality-ingress

Runtime surfaces
----------------

.. toctree::
   :maxdepth: 1

   web

Names
-----

Three names are easy to confuse, so this project uses them distinctly.

* ``fresh-fvsbc`` is this project. Prose writes it with hyphens, and Python
  identifiers write it ``fresh_fvsbc``.
* **FVS-BC** is the FVS variant that this project wraps. It stays ``bc``
  wherever FVS or PyFVS names it, as in the build flag ``-Dfvsvariants=bc``.
* ``pyfvs.fvsbc`` and ``FVSbc`` name FVS's own artifacts: PyFVS's BC extension
  module, and the variant as the FVS source tree spells it.

`ADR 0005` decides this. Each contract names the revision of the pinned fork it
was read from and separates what is verified from what is not; the reading
method is ``notes/reference/bc-treelist-and-species.md``.
