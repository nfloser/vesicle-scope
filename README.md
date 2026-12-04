# VesicleScope

VesicleScope models extracellular-vesicle (EV) transport and cell-to-cell communication for research. Biological assumptions and parameters require documented evidence.

The current research question is:

> How do recipient-cell density, donor-recipient distance, EV release, extracellular transport and recipient uptake interact to determine the spatial communication range predicted by a tissue-scale EV transport model?

Every biological mechanism and parameter needs documented provenance, context and limitations before it enters the model. The CLI and loopback-only browser workspace share validated experiment and run-bundle contracts; the interface does not introduce a separate scientific execution path.

## Status

**Current research release: VesicleScope 0.5.0.** The continuum BioFVM path has numerical verification against analytical and synthetic benchmarks. It supports finite donor/recipient geometry, time-dependent release and uptake schedules, reproducible runs, provenance-bearing experiment and measurement files, explicit experiment batches with deterministic OMEX export, conservative stored-run ensemble summaries and exact persisted-time comparison. The CLI and local evidence-aware workspace expose the same scientific contracts.

VesicleScope is **not yet externally biologically validated as a predictive EV model**. Current reviewed numerical examples are synthetic unless explicitly labelled otherwise. Results must continue to distinguish analytical references, synthetic benchmarks, simulations, fitted values and experimental measurements.

First external constraint: under steady-state linear transport, the public Colombo et al. 2025 tumour landmarks fix one quantity, the EV transport length scale λ = √(D/k_eff) ≈ 17–25 µm. With free-solution diffusion this would require minute-scale loss, so tumour EV transport must be strongly hindered or captured fast. The same relation shows that a perturbation acting only on EV release cannot change the spatial range, only the threshold reach (logarithmically). See [Colombo length-scale constraint](docs/research/colombo-length-scale-constraint.md).

A curated [EV evidence registry](docs/research/evidence-registry.md) holds 47 source-linked quantities and hormone/stimulus effects from 38 sources (`vesiclescope evidence list`). It is browsable in the UI together with a stimulus × outcome evidence map and a BioFVM-backed hormone scenario editor. Combining its records shows that free diffusion in tumour tissue would need EV capture faster than blood clearance. It also shows that interstitial convection is comparable to or stronger than diffusion over the observed length scale. An analytical [advection and ECM-binding layer](docs/research/advection-ecm-binding.md) quantifies this: the tumour landmarks tolerate only low local flow, and purely reversible binding leaves the free steady profile unchanged.

See:

- [vision, scope and feasibility ladder](docs/vision.md)
- [research landscape](docs/research/landscape.md)
- [architecture baseline](docs/architecture.md)
- [product readiness](docs/product-readiness.md)
- [deterministic simulation run bundles](docs/run-bundles.md)
- [external experiment documents](docs/experiment-files.md)
- [external experiment execution and run inspection](docs/external-execution.md)
- [explicit experiment batches](docs/experiment-batches.md)
- [offline stored-run analysis](docs/stored-run-analysis.md)
- [COMBINE / OMEX project archives](docs/combine-archives.md)
- [OMEX-before-SED-ML interoperability decision](docs/research/combine-archive-interoperability.md)
- [Local measured-data audit](docs/measured-data.md)
- [blood-derived longitudinal EV measurement workflow](docs/research/blood-ev-longitudinal-workflow.md)
- [EV evidence registry and cross-source synthesis](docs/research/evidence-registry.md)
- [Colombo 2025 length-scale constraint](docs/research/colombo-length-scale-constraint.md)
- [advection and reversible ECM binding](docs/research/advection-ecm-binding.md)
- [time-resolved dose-response for exposures](docs/research/dose-response-exposure-model.md)
- [hormone/stimulus perturbation and EV phenotype model](docs/research/hormone-ev-perturbation-model.md)
- [EV measurement and phenotype workspace](docs/research-workspace-ui.md)
- [Smoldyn particle-comparison research gate](docs/research/smoldyn-particle-comparison-gate.md)
- [interactive synthetic experiment editor](docs/synthetic-experiment-editor.md)
- [first engine decision](docs/decisions/0001-first-engine.md)
- [parameter provenance contract](docs/parameter-provenance.md)
- [synthetic transport benchmark](docs/transport-benchmark.md)
- [BioFVM transport adapter](docs/biofvm-adapter.md)
- [BioFVM engine setup](docs/engine-setup.md)
- [BioFVM diffusion verification](docs/research/biofvm-diffusion-benchmark.md)
- [localized release model baseline](docs/research/localized-release-model.md)
- [finite circular donor footprint](docs/research/finite-donor-footprint.md)
- [donor-boundary radial profile](docs/research/donor-boundary-radial-profile.md)
- [synthetic donor-boundary profile figure](docs/research/synthetic-donor-boundary-figure.md)
- [synthetic diffusion × uptake factor experiment](docs/research/diffusion-uptake-factor-experiment.md)
- [explicit stored-run uncertainty ensembles](docs/research/uncertainty-ensemble.md)
- [recipient uptake model baseline](docs/research/recipient-uptake-model.md)
- [finite circular recipient footprint](docs/research/finite-recipient-footprint.md)
- [recipient population model baseline](docs/research/recipient-population-model.md)
- [recipient count and planar-density analysis](docs/research/recipient-density-analysis.md)
- [finite recipient count and planar-density sweep](docs/research/finite-recipient-count-sweep.md)
- [first reproducible synthetic population figure](docs/research/synthetic-population-figure.md)
- [donor-recipient distance model baseline](docs/research/donor-recipient-distance-model.md)
- [Colombo 2025 tumour-distance validation target](docs/research/colombo-2025-validation-target.md)
- [spatial field result contract](docs/spatial-field-results.md)
- [third-party software record](THIRD_PARTY.md)

## Scientific principles

VesicleScope is designed around a few non-negotiable rules:

- use current EV terminology and reporting guidance, including MISEV2023;
- never silently turn an assumption into a biological constant;
- carry units and evidence provenance with scientifically meaningful parameters;
- make simulation experiments reproducible from model, configuration, solver settings, seed and software version;
- validate numerics before interpreting biology;
- quantify uncertainty rather than hiding it;
- compare model classes when the model choice can change the biological conclusion;
- reuse established scientific software instead of rebuilding solvers without a measured reason.

## Model scope

The executable model is a verified continuum transport model in a bounded 2D tissue-scale domain with explicit physical slice thickness:

- finite donor and recipient cells;
- EV release as a source term, optionally with a piecewise-constant time schedule;
- diffusion and optional decay/clearance where its parameterization is supported;
- recipient uptake with a documented model, optionally time-scheduled;
- spatial and temporal outputs, parameter provenance and reproducible headless execution.

Analytical layers sit beside the solver rather than inside it: steady-state length scales and threshold reach, the Colombo 2025 length-scale inference, exposure dose-response schedules, and steady 1D advection with reversible ECM binding.

Not modelled: cargo-mediated phenotype effects, receptor-level biology, 3D tissue, spatial advection or binding in the solver, and particle (Smoldyn-type) models. Each is added only when a research question and evidence justify it, not for realism.

## Generate the synthetic population figure

The first figure is deliberately a **synthetic fixed-grid verification**, not experimental evidence. It now uses the verified finite circular recipient scenarios: the final 8-recipient extracellular concentration field plus the controlled finite 2/4/8 recipient-count sensitivity at the reviewed 10 micron grid. Issue #33 independently confirmed the same qualitative count ordering at 5 micron resolution.

```bash
python -m pip install -r requirements-figures.txt
bash scripts/fetch-physicell.sh
make -f native/biofvm_benchmark/Makefile runner
python -m scripts.generate_population_figure \
  --runner build/native/biofvm_transport_runner \
  --output build/figures/recipient-count.svg
```

Recipient circles are rendered from each scenario's declared 15 micron footprint radius in physical x/y coordinates; the renderer does not infer geometry from voxel size or effective uptake volume.

Matplotlib is an optional visualization dependency; the numerical engine and core analysis layer do not depend on it. CI independently regenerates and validates the SVG.

See [the short demonstration guide](docs/demo.md) for installation and a reproducible walkthrough.

## Install and first run

VesicleScope now has an installable headless interface. The scientific core has no mandatory Python runtime dependency; figure generation remains optional.

```bash
python -m pip install .
vesiclescope --version
vesiclescope examples
vesiclescope experiment export-example diffusion-uptake-baseline --output experiment.json
vesiclescope experiment validate experiment.json
vesiclescope experiment inspect experiment.json
```

To run the reviewed synthetic diffusion × uptake workflow with figures:

```bash
python -m pip install '.[figures]'
vesiclescope engine status
vesiclescope engine build --output build/native/biofvm_transport_runner

vesiclescope run diffusion-uptake-factor \
  --runner build/native/biofvm_transport_runner \
  --revision "$(git rev-parse HEAD)" \
  --output-dir build/diffusion-uptake
```

The workflow writes a deterministic summary, one SVG interaction figure and nine durable run bundles. It is a controlled synthetic model-behaviour experiment and **not experimental evidence**.

See [product readiness](docs/product-readiness.md) and [v0.5.0 release notes](docs/releases/v0.5.0.md) for the supported product boundary and remaining scientific limitations.


## Local interactive workspace

The same validated experiment documents and deterministic run bundles used by the CLI are available through a loopback-only browser workspace.

```bash
vesiclescope workspace init ./workspace
vesiclescope engine build
vesiclescope ui \
  --workspace ./workspace \
  --revision "$(git rev-parse HEAD)"
```

`--runner` defaults to the engine written by `vesiclescope engine build`; pass it explicitly to use another build. The UI binds to `127.0.0.1` by default. It can create/import experiments, derive new provenance-safe variants from synthetic benchmarks, launch runs with explicit numerical settings, inspect stored spatial fields and time series, compare runs at their actual persisted spatial times, and import/export reproducible COMBINE/OMEX projects. The research views keep assay provenance, marker/cargo evidence and explicit unknowns visible; phenotype execution requires an explicit mapping to a study-declared transport experiment. Two-run maps use stable compatible scales, independent or synchronized discrete time navigation and an exact-time right-minus-left view. No intermediate field is interpolated or reconstructed from an end field.

## Model-comparison direction

A long-term goal is to run equivalent scenarios through continuum and discrete/stochastic representations and identify regimes where model choice materially changes predicted exposure, uptake, arrival time or communication range.

The current research baseline identifies BioFVM as the first continuum-engine candidate and Smoldyn as a later particle-model candidate. The rationale and licensing caveats are documented before implementation.

## Reproducibility

Every run bundle records the experiment, numerical settings, engine pin, VesicleScope revision and a payload digest. The continuum solver is deterministic, so there is no random seed to carry. Experiments, batches and stored runs can be exchanged as deterministic COMBINE/OMEX archives (see [OMEX-before-SED-ML decision](docs/research/combine-archive-interoperability.md)). Calibration has not started; PEtab will be evaluated before any custom fitting format is defined.

## What VesicleScope does not claim

VesicleScope is research software. It is not a medical device, diagnostic system or clinical decision tool.

A simulation result should be read as:

> Under model X, parameterization Y, assumptions Z and numerical method N, the simulation predicts ...

—not as a claim that EVs universally behave that way.

## Repository policy

VesicleScope is open-source software licensed under the [Apache License 2.0](LICENSE). Copyright 2026 Nils Flöser and VesicleScope contributors.

The license covers VesicleScope's own source code and documentation. Third-party software (for example BioFVM/PhysiCell and Matplotlib), external datasets and published figures keep their own licenses and citation requirements; see [THIRD_PARTY.md](THIRD_PARTY.md). Fetching or referencing a third-party resource does not relicense it.

If you use VesicleScope in research, please cite it using [CITATION.cff](CITATION.cff) and cite the underlying engines listed in THIRD_PARTY.md.

## Development

Repository-specific scientific rules are in [AGENTS.md](AGENTS.md). Human contribution guidance is in [CONTRIBUTING.md](CONTRIBUTING.md), and security reporting guidance is in [SECURITY.md](SECURITY.md).

Current work is tracked through GitHub issues and pull requests. Implementation does not proceed directly on `main`.
