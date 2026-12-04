# Changelog

## 0.5.0

First external constraint, an evidence registry and analytical transport extensions on top of the verified BioFVM path. Runners built by 0.4.0 must be rebuilt (`vesiclescope engine build`). VesicleScope is now licensed under Apache-2.0.

### Research

- infer the transport length scale λ = √(D/k_eff) ≈ 17–25 µm constrained by the public Colombo 2025 landmarks under explicit planar, spherical-section and 2D-slab assumptions (#140);
- add closed-form steady-state donor profiles and cumulative signal fractions, verified against the pinned BioFVM runner (max. error 0.013 at 5 µm, 0.006 at 2.5 µm grid);
- propagate release, loss and diffusion multipliers to length scale and threshold reach as the analytical backbone for hormone effects, with a reproducible three-panel figure;
- add a time-resolved effect-compartment dose-response layer that turns a declared exposure into a release or uptake rate schedule, with weakest-evidence propagation and full parameter derivation;
- add a verified BioFVM workflow comparing baseline and exposure-driven variants; uptake effects act immediately on recipients while release effects arrive after transport;
- add an analytical steady state for advection–diffusion–loss with pseudo-first-order reversible binding to immobile matrix sites (the Sariano 2023 model class), verified against an independent finite-difference solve with second-order convergence, mass balance, the no-flow limit and the fast-exchange relaxation limit (#150). Purely reversible binding leaves the free steady profile unchanged; it scales total signal by 1 + k_on/k_off and slows the approach to steady state.

- quantify direction-averaged signal around a point source in uniform flow (exact `I0`/`K0` solutions for a 3D section along or across the flow and a 2D slab), verified against an independent plane integration to 1.3 × 10⁻⁷. Averaging raises the flow the Colombo tail bound tolerates by about 1.6× over the flow-axis worst case (3D section: 0.22–0.38 µm/s); a section across the flow tolerates any flow (#156).

### Evidence

- add a curated, source-linked EV evidence registry (38 sources, 47 records: release, clearance, uptake, transport, blood concentration, size, tissue geometry, flow, and hormone/physiological effects) with validation, query API, `ScientificParameter` conversion, SQLite export and `vesiclescope evidence` commands;
- add a cross-source synthesis with unit-aware half-lives: free diffusion in tumour tissue would require local EV loss 1.4–14× faster than mouse blood clearance; interstitial convection reaches Pe ≈ 1.5–3.7; small EVs exceed typical brain extracellular channel widths; at the measured 0.6 µm/s tissue flow the field would be strongly one-sided, and the Colombo tail bound tolerates only 0.13–0.65 µm/s along the flow axis.

### Engine

- add optional piecewise-constant release and uptake rate schedules to the experiment contract, run-bundle encoding and native BioFVM runner; verify schedule mass balance, bit-identical unit schedules, zero-uptake segments and schedule/rate equivalence. The runner result format changed: runners built earlier must be rebuilt, and an old runner is rejected with a rebuild message.

### Product

- add UI views: an evidence browser with filters, source links, cross-source synthesis and a stimulus × outcome map, plus a hormone scenario editor that runs baseline vs exposure-driven BioFVM simulations with charts; browser acceptance covers both views on desktop and mobile;
- `--runner` defaults to the engine written by `vesiclescope engine build` for `run`, `experiment run`, `experiment run-batch` and `ui`, with a clear error when it is missing; every CLI subcommand has help text (#152);
- add `docs/vision.md` with the feasibility ladder from explanation to replacing selected experiments.

### Licensing

- license VesicleScope's own code and documentation under Apache-2.0; third-party software and data keep their own terms;
- add `CITATION.cff` for software citation.

### Scientific limits

- not externally biologically validated as a predictive EV model; the Colombo constraint fixes one length scale under steady linear transport, not D and k separately;
- advection and binding are analytical (1D, steady, linear) and not part of the BioFVM runner;
- no evidence record yet gives a hormone dose-response magnitude or an uptake effect;
- issues #94 (mucus workbook provenance) and #83 (Smoldyn licensing and equivalence) remain open gates.

## 0.4.0

### Product

- add the evidence-aware measurement, pre-analytics, phenotype marker/cargo and perturbation workspace;
- execute explicitly mapped phenotype populations through the canonical BioFVM workflow;
- navigate every persisted spatial snapshot with independent sliders, actual stored times, Play/Pause and an explicit optional synchronization rule;
- compare two large spatial maps with complete run names, changed parameters and one stable compatible concentration scale;
- show right-minus-left differences only for exact compatible stored fields and preserve end-field-only legacy runs;
- separate extracellular and internalized time series and report absolute/relative selected-time differences with explicit zero-denominator behavior;
- overlay measured and simulated values only at exact stored times after explicit observation mapping;
- export deterministic scientific SVG comparisons with provenance and numerical identity.

### Reproducibility and quality

- add real Chromium interaction acceptance at desktop and mobile widths with reviewed screenshots;
- retain deterministic COMBINE/OMEX single and batch exchange from the 0.3.0 development line;
- verify unit, browser, wheel, scientific-figure, Windows-native and BioFVM workflows before release publication;
- document the complete Windows GNU/OpenMP prerequisite, including the MSYS2 UCRT64 `libgomp` package.

### Scientific limits

All browser fixtures remain synthetic software-verification inputs. Exact-time overlays are comparisons, not fitting, and no missing field is interpolated. External biological calibration, the unresolved mucus-workbook analysis provenance and alternate particle-engine licensing remain separate gates.


## 0.3.0

### Product

- package one VesicleScope experiment plus optional validated run bundles in a deterministic COMBINE/OMEX archive;
- package explicit ordered multi-experiment projects with matching stored runs and a deterministic batch manifest;
- inspect OMEX projects without solver execution while reusing experiment/run integrity and scientific contracts;
- import and export COMBINE/OMEX projects through the local browser workspace without a separate scientific path.

### Scientific limits

- explicitly defer SED-ML compatibility until the spatial BioFVM experiment has an honestly portable model/execution representation;
- retain external biological calibration, alternate-engine licensing and evidence-backed inference as separate gates.


## 0.2.0

Completes the current dataset-independent Linux/Windows VesicleScope research-product scope.

### Product

- add a provenance-safe interactive editor for deriving new immutable variants from fully synthetic benchmark experiments;
- execute explicit ordered experiment batches and persist a deterministic member manifest consumable by ensemble analysis;
- add explicit stored-run ensemble summaries for conservative uncertainty propagation without hidden biological distributions or confidence-interval claims;
- compare completed run bundles across their recorded extracellular/internalized time series without interpolation;
- subtract directly compatible final spatial fields as right minus left, with explicit incompatibility reasons instead of silent resampling;
- export deterministic full run-comparison JSON with source-bundle payload digests and exact revisions;
- expose the richer stored-run comparison through the loopback browser workspace.

### Reproducibility and quality

- retain the complete Linux/Windows package, native BioFVM, figure and HTTP/native end-to-end CI matrix;
- add installed-wheel dependency consistency checks;
- syntax-check the packaged inline browser client in CI;
- add contributor and security-reporting policies for the public research repository;
- publish v0.1.0 from its immutable historical release boundary before finalizing 0.2.0.

### Scientific limits

Version 0.2.0 remains a research tool whose reviewed examples are numerical/synthetic unless explicitly documented otherwise. Empirical ensemble summaries are not confidence intervals, numerical run comparisons are not biological rankings, and stronger external validation/calibration remains gated on suitable experimental data and context.

## 0.1.0

First installable VesicleScope research-product release.

### Product

- installable Python package with the `vesiclescope` CLI;
- deterministic external experiment documents with validation and inspection;
- execution of supported experiment files through the pinned BioFVM path;
- deterministic run bundles with integrity digest and exact VesicleScope revision;
- offline run inspection, comparison and SVG regeneration;
- loopback-only interactive workspace for experiment import/creation, execution, run inspection and download;
- automated pinned BioFVM setup on verified Linux and Windows product paths.

### Scientific and numerical core

- explicit provenance-aware scientific parameters and units;
- verified diffusion/decay transport baseline;
- finite circular donor release geometry;
- finite circular recipient uptake geometry;
- normalized spatial fields and identifier-stable uptake time series;
- recipient population, donor-distance and donor-boundary analyses;
- controlled synthetic diffusion × uptake interaction experiment;
- reproducible scientific SVG figures.

### Reproducibility and quality

- analytical and native BioFVM verification;
- mass-accounting checks;
- spatial/timestep refinement checks where applicable;
- deterministic artifact serialization;
- end-to-end HTTP workspace regression using the real native runner;
- Linux and Windows CI product paths;
- explicit scientific-status labels separating synthetic simulation from experimental evidence.

### Scientific limitations

Version 0.1.0 is a research tool, not a biologically validated universal EV predictor. The first external Colombo 2025 validation context still has documented data/calibration blockers. Uncertainty propagation, measured-data calibration and continuum-versus-particle model comparison remain separate research milestones.
