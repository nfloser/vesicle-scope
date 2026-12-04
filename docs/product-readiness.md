# Product readiness

This document tracks the gap between the verified research core and a finished VesicleScope product.

## Product surfaces already available

- evidence/provenance-aware scientific parameter contracts;
- verified BioFVM transport adapter and pinned upstream identity;
- finite donor and finite recipient geometries;
- release, diffusion, decay and uptake pathways used in reviewed synthetic verification;
- normalized spatial fields and recipient uptake time series;
- deterministic run bundles with exact VesicleScope revision and payload digest;
- engine-independent analyses and reproducible SVG figures;
- controlled multi-condition diffusion × uptake workflow;
- installable Python package and headless `vesiclescope` CLI.

## v0.1.0 release assessment

The dataset-independent v0.1.0 product surface is now complete enough for a first Linux/Windows research release, subject to green release-candidate CI from the built wheel.

The remaining items below are either usability/packaging follow-ups or scientific extensions that require their own evidence/data gates; they are not hidden placeholders in the released execution path.

### User-defined experiments

A deterministic external experiment document is available for export, validation and inspection, and supported documents can be executed directly through the installed CLI with explicit numerical settings. The local workspace now also provides a provenance-safe interactive editor for fully synthetic benchmarks: edits create a new immutable experiment, preserve units/geometry/synthetic evidence, and refuse evidence-backed parameters rather than silently carrying old provenance onto new values.

### Run inspection and comparison

Completed run bundles can be verified and inspected without rerunning the solver. Stored-run comparison now preserves both recorded quantity time axes without interpolation and provides direct final-field subtraction only when units, domain, grid and final snapshot time are compatible. The same comparison is available through CLI JSON export and the local browser workspace. A verified bundle can also regenerate a deterministic offline SVG containing its final spatial field, normalized extracellular/internalized time series, units, engine/numerical settings and exact VesicleScope revision.

### Native engine installation

The installed CLI can report engine readiness, fetch/verify the exact reviewed PhysiCell checkout and compile the packaged canonical BioFVM transport runner. Linux and Windows paths use platform-appropriate cache/output naming and are continuously verified with GNU-compatible C++/OpenMP toolchains. Prebuilt binary distribution and macOS validation remain later packaging work rather than blockers for the first Linux/Windows research release.

### Interactive product surface

A local browser-based workspace is now implemented on top of the same experiment documents, run bundles and execution/comparison services as the CLI. It is loopback-only by default, confines artifacts to explicit workspace directories and can create/import experiments, launch runs, inspect stored spatial/time-series outputs, compare runs and download persisted JSON artifacts.

The loopback HTTP product path is exercised end to end in native-engine CI: a fresh workspace creates the reviewed baseline through the HTTP API, derives a new synthetic variant through the same provenance-safe domain boundary, executes it with explicit numerics, persists deterministic run bundles, compares stored series and exact compatible fields, and downloads validated artifacts. Real Chromium acceptance additionally exercises measurement/population selection, exact-time overlays, independent time sliders, synchronization, playback and responsive desktop/mobile layouts. The generated screenshots are retained as review artifacts.

### Uncertainty and calibration

The 0.2 development line now includes the first engine-independent uncertainty-propagation boundary: an explicit ordered ensemble of stored run bundles can be summarized at final extracellular/internalized endpoints without rerunning BioFVM or inventing parameter distributions. It reports descriptive statistics and, only for sufficiently large supplied ensembles, a clearly labelled empirical percentile interval that is not presented as a confidence interval.

Users can also execute an explicit ordered set of validated experiment documents as one deterministic batch. Every member remains a normal run bundle, while the completed batch manifest preserves input order, experiment identity, numerics, revision and bundle digest. This connects user-supplied finite designs to the stored-run ensemble analysis without introducing a sampler or hidden parameter mutation.

Random sampling, evidence-backed parameter distributions, formal sensitivity indices and parameter inference remain separate scientific capabilities. They require their own research gate; calibration additionally requires suitable measured data. Synthetic inputs may verify generic mechanics but cannot establish biological validity.

### External biological validation

The Colombo 2025 target documents the first external validation context and its blockers. A finished research product can ship with clearly documented validation limits, but biological claims cannot be upgraded until suitable data and experimental context are available.

### Alternate model classes

Continuum-versus-particle comparison remains a research objective, not a current product capability. Adding Smoldyn or another engine requires a separate evidence/architecture decision and equivalent experiment semantics.

## Release gate

A production-quality VesicleScope release requires all dataset-independent product capabilities selected for that release to be:

1. integrated through one scientific contract;
2. installable through a documented route;
3. exercised end to end;
4. covered by appropriate unit/integration/regression tests;
5. reproducible from persisted inputs and outputs;
6. documented for users and contributors;
7. explicit about scientific limitations;
8. free of known critical defects or placeholder behavior.

External data-dependent validation may remain a documented blocker for stronger biological claims; it is not a reason to leave generic product mechanics unfinished.


## Final dataset-independent gap audit for v0.1.0

The release candidate is expected to satisfy the current release gate as follows:

- **one scientific contract:** CLI, browser workspace and stored-run tools reuse the same experiment and run-bundle models;
- **installable route:** standard Python wheel plus automated pinned BioFVM source/build path;
- **end-to-end execution:** external experiment and local HTTP workspace paths execute the real pinned native runner in CI;
- **tests:** unit, analytical, native integration, figure, Linux product, Windows product and HTTP end-to-end coverage are active;
- **reproducibility:** exact VesicleScope revision, engine identity, numerics, parameter provenance and deterministic artifact digests are persisted;
- **offline inspection:** completed runs can be validated, inspected, compared and rendered without solver reruns;
- **documentation:** first-run, engine setup, experiment format, execution, stored-run analysis, research assumptions and release limitations are documented;
- **scientific claims:** synthetic/numerical verification is explicitly separated from external biological validation;
- **release artifact:** CI builds a 0.1.0 wheel, installs it into a clean environment and verifies CLI, UI asset, native runner source and experiment-document workflow.

No known critical dataset-independent v0.1.0 product gap remains if that release-candidate CI passes.

The following are intentionally outside the v0.1.0 release claim:

- external biological validation beyond currently available/public context;
- measured-data calibration and uncertainty inference;
- particle/continuum model comparison;
- macOS validation and prebuilt native-engine binaries;
- medical, diagnostic or clinical use.


## Final dataset-independent gap audit for v0.2.0

Version 0.2.0 is the completed product boundary for the currently selected dataset-independent Linux/Windows research scope.

The release gate is satisfied as follows:

- **one scientific contract:** CLI, local browser workspace, experiment documents, batch execution, run bundles, analyses and figures share the same domain/result contracts;
- **provenance-safe authoring:** the interactive editor creates new immutable variants only from fully synthetic benchmarks and refuses evidence-backed mutation without an explicit future provenance-editing design;
- **execution and persistence:** single experiments and explicit ordered batches execute through the same pinned native BioFVM path and persist deterministic run artifacts with exact revision/engine/numerical identity;
- **offline analysis:** stored runs can be inspected, rendered, conservatively summarized as explicit ensembles and compared across recorded time series and directly compatible final fields without solver reruns or hidden interpolation;
- **supported installation:** wheel installation plus the reviewed source-build engine path is continuously verified on Linux and Windows;
- **interactive product path:** the loopback HTTP workspace is exercised end to end with the real native runner; the packaged inline browser client is syntax-checked in release CI;
- **quality:** unit/regression, analytical, native integration, figures, package, Windows product and HTTP/native E2E checks are required; installed-wheel dependency consistency is checked with `pip check`;
- **governance:** `CONTRIBUTING.md`, `SECURITY.md`, `AGENTS.md`, architecture/research documentation and release notes define contribution, security and scientific-claim boundaries;
- **reproducibility:** exact revisions, solver identity, units, parameter provenance, deterministic serialization and payload digests remain first-class release requirements;
- **known defects/placeholders:** no known critical defect or fake/demo-only scientific path remains in the selected release scope.

The following remain explicit research, data or platform-extension gates and are **not** represented as finished biological capabilities:

- external biological calibration/validation beyond the currently documented Colombo 2025 public context requires suitable measured/raw data and experimental context;
- evidence-backed parameter distributions, formal sensitivity analysis and inference require a separate scientific research gate; calibration additionally requires suitable measurements;
- continuum-versus-particle comparison requires equivalent experiment semantics plus a reviewed alternate-engine decision before implementation;
- macOS and prebuilt native binaries are not in the supported v0.2.0 platform boundary; Linux and Windows retain the reproducible source-build route;
- medical, diagnostic and clinical use are outside product scope.

Within that declared boundary, no known critical dataset-independent product gap remains for v0.2.0.

## Final dataset-independent gap audit for v0.3.0

The selected 0.3.0 scope adds standards-oriented project exchange to the completed
0.2.0 continuum workflow. Single and ordered multi-experiment OMEX creation,
inspection, CLI and browser exchange share the same validated experiment/run
contracts. Batch import validates before writes, uses collision-safe exclusive
creation and rolls back new artifacts after errors; existing files are preserved.
Archive exchange does not invoke the solver or imply SED-ML portability.

The [demonstration guide](demo.md) describes the supported installation and user
workflow. The [release notes](releases/v0.3.0.md) state platform, metadata and
scientific limitations. Release publication must wait for all exact-commit native,
unit, package and figure CI checks and independently verify the installed wheel.

No known critical gap remains in that selected dataset-independent scope after
the release gate passes. This is a completed continuum research-product release,
not completion of all long-term scientific objectives. The external Colombo raw
measurement/mapping gate, Smoldyn license/equivalence gate, evidence-backed
inference and unsupported platform work remain explicit. They cannot be closed
by synthetic tests, release packaging or relabelling output as measured biology.


## Final dataset-independent gap audit for v0.4.0

Version 0.4.0 adds the completed evidence-aware research workspace to the
released Linux/Windows continuum product. Measurement datasets, perturbation
studies, phenotype-specific population runs and ordinary transport runs remain
separate integrity-checked artifacts connected only through explicit references
and mappings.

The release gate is satisfied when the exact candidate commit verifies:

- provenance and assay context remain visible next to longitudinal measurements;
- marker/cargo evidence and unsupported effects remain explicit rather than
  becoming implicit solver inputs;
- phenotype populations execute only after explicit assignment to
  study-declared transport experiments;
- every map is a persisted spatial snapshot with its actual stored time;
- two-run playback and synchronization traverse only discrete stored snapshots;
- compatible maps share one stable concentration scale across both full stored
  sequences, while incompatible units retain labelled independent scales;
- right-minus-left spatial subtraction requires equal stored times, units,
  grids and physical domains and never interpolates or resamples;
- end-field-only v1 runs remain readable with unavailable temporal controls
  visibly disabled;
- measured/model overlays require explicit observable mapping and exact stored
  times and do not perform calibration or implicit unit conversion;
- deterministic SVG export retains run identity, scientific status, units,
  numerical settings and the right-minus-left sign convention;
- Chromium interaction and screenshot acceptance passes at 1440 × 1000 and
  390 × 844 alongside unit, package, figure, Windows-native and BioFVM jobs;
- the clean wheel contains the UI, native runner source and version 0.4.0.

The release does not claim that synthetic browser fixtures validate EV biology.
Issue #94 remains the scoped external data/provenance gate before fitting the
reviewed mucus workbook. Issue #83 remains the scoped license/equivalence gate
before a Smoldyn adapter. Evidence-backed distributions, formal sensitivity
indices and parameter inference still require dedicated research designs;
calibration additionally requires suitable measurements.

Within this declared 0.4.0 boundary, no known critical dataset-independent
workspace gap remains once exact-commit release CI passes. This is not a claim
that every long-term VesicleScope scientific objective is complete.


## Public-data and license evidence update (through 2026-11-14)

[Primary-data inventory](research/public-ev-data-review.md): two original bacterial
EV/mucus workbooks were downloaded and hashed. All 13 Dryad v3 files were
obtained and hash-verified; the read-only reconciliation compares 19,281 ordered
particle values with 19,430 in the reviewed DRUM workbook. The 149 additional
DRUM values, unreproduced stored summaries and unknown CVM filtering provenance
mean parameter fitting remains blocked. Scientific validation status is unchanged
because this bacterial mucus context and its particle-MSD observable do not
validate the separate tumour target or map directly to a BioFVM concentration
field.

[Official Smoldyn 2.75 license evidence](research/smoldyn-2.75-license-review.md) narrows the candidate to a user-supplied native standalone executable. No bundled/runtime dependency is cleared or added.


## Executable measured-data audit (2026-10-06)

The [local audit command](measured-data.md) now verifies and reads the actual mucus transport workbook without modifying it. Primary Figure 2 establishes µm² at one second. All ten samples and 80 groups remain separate. Stored-versus-recomputed mean differences are exposed and prevent automatic fitting; neither those differences nor unit mapping establish tumor validation. Noncommercial research use is explicitly declared, with source attribution and redistribution restrictions retained.


## Executable EV perturbation extension (2026-10-07)

The dataset-independent scientific core can now resolve explicit perturbation
mappings into phenotype-specific release, uptake and decay inputs and execute
multiple independent EV populations through the existing verified BioFVM
single-population path. Marker/cargo evidence and unmapped qualitative effects
remain annotations rather than implicit solver behavior.

A deterministic multi-population run bundle preserves the perturbation study,
baseline experiments, mapping audits and the existing complete child run bundle
for each phenotype. An explicit measured-versus-predicted adapter aligns only
exact stored time points and never copies an observed assay value into a model
parameter.

The two-population native verification gate checks cumulative release mass
balance and final integrated quantity across grid/timestep refinement. This does
not close biological calibration: real blood/plasma assay outputs still require
context-matched observation models and measured data before quantitative
validation claims are justified.

See [executable phenotype-specific perturbation transport](research/perturbation-transport-execution.md).


## Final dataset-independent gap audit for v0.5.0

Version 0.5.0 extends the released Linux/Windows continuum product with the
first external constraint, the evidence registry and analytical transport
layers. The release gate is satisfied when the exact candidate commit verifies:

- the evidence registry validates (unique IDs, resolvable sources, units,
  evidence categories, limitations) and the cross-source synthesis is
  reproducible from the CLI, the Python API and the workspace;
- the Colombo length-scale inference and closed-form donor profiles agree with
  the pinned BioFVM runner within the documented grid error;
- piecewise-constant release and uptake schedules conserve mass in BioFVM, unit
  schedules reproduce constant-rate runs bit for bit, and runners built for an
  older result format are rejected with a rebuild message;
- the advection/binding closed form agrees with an independent
  finite-difference solve (second-order convergence) and satisfies mass
  balance and the no-flow and fast-exchange limits;
- run bundles and experiment documents written by 0.4.0 remain readable;
- every CLI subcommand has help text, and commands that execute simulations
  find the engine built by `vesiclescope engine build` without a hand-typed
  path;
- Chromium acceptance covers the evidence browser, synthesis and hormone
  scenario editor at desktop and mobile sizes alongside unit, package, figure,
  Windows-native and BioFVM jobs;
- the clean wheel contains the UI, evidence data, native runner source and
  version 0.5.0.

The release does not claim biological validity. The Colombo constraint fixes
one length scale, not diffusion and loss separately. Advection and binding are
analytical and not part of the solver. No registry source yet gives a hormone
dose-response magnitude or an uptake effect. Issues #94 and #83 remain the
external data and Smoldyn gates.
