# Interstitial advection and reversible ECM binding

Issues: #150, #156
Status: analytical steady-state layer; verified against an independent finite-difference solve; not part of the BioFVM runner

## Why

The evidence synthesis ([evidence-registry.md](evidence-registry.md)) showed
that interstitial convection is comparable to or stronger than diffusion over
the Colombo tumour length scale (Pe 1.5–3.7 at free diffusion, larger for any
hindered diffusion). Sariano et al. 2023 found convection to be the dominant EV
transport mechanism in a laminin-rich ECM device and found that integrin-mediated
ECM binding shaped the concentration. The transport model had neither mechanism.

BioFVM solves diffusion–decay only, so this step adds the closed-form steady
state of the extended model as an analytical layer (`vesiclescope.analysis.advection`).
It extends the length-scale backbone in
[colombo-length-scale-constraint.md](colombo-length-scale-constraint.md).

## Evidence reviewed

| Source | What it supports | Category |
| --- | --- | --- |
| Sariano et al. 2023, J. Extracell. Vesicles 12:e12323, doi:10.1002/jev2.12323 (PMC10114097) | Model class: convection–diffusion with pseudo-first-order reversible binding `EV + B ⇌ EVB` to immobile, excess sites; `k_on` and `k_off` not separately identifiable, only `k_on·B_eq` and `K_d`. Device flow 0.15–0.75 µm/s; convection dominant. High-affinity binding raised total (free + bound) EV concentration about two-fold in silico. | model structure, related context |
| Sariano et al. 2023, section 3.2 | EV diffusion in 3 mg/mL laminin-rich ECM by FRAP: mean 3.80 × 10⁻¹² m²/s (228 µm²/min), broadly independent of cell line or integrin blocking. Recorded as `ev-ecm-diffusion-frap`. | measured, related context (hydrogel) |
| Chary & Jain (registry `interstitial-flow-velocity-tissue`) | Interstitial fluid velocity about 0.6 µm/s in rabbit ear-chamber tissue. | measured, related context |
| Boucher, Baxter & Jain 1990, Cancer Res. 50:4478, PMID 2369726 | Interstitial fluid pressure is elevated and nearly uniform in the tumour interior and drops steeply at the periphery, so interstitial flow is low inside tumours and outward at the margin. | context for interpretation only, not a parameter |

Existing software: Sariano et al. used COMSOL Multiphysics (proprietary) for the
same model class. No maintained open EV transport package with advection and
binding was found. The model is small enough that a closed form is the most
transparent implementation; the numerical check below is a test oracle, not a
product solver.

## Model

One dimension along the flow (`x > 0` downstream), source strength `Q` at `x = 0`:

```text
∂c/∂t = D c'' − v c' − k c − k_on c + k_off b + Q δ(x)
∂b/∂t = k_on c − (k_off + k_b) b
```

`c` free EVs, `b` EVs bound to immobile matrix sites, `k` first-order loss of free
EVs (uptake, clearance), `k_on` pseudo-first-order binding rate (site density
included), `k_b` loss of bound EVs (internalization or degradation while bound;
0 for purely reversible binding).

### Steady state

```text
b = k_on / (k_off + k_b) · c
k_eff = k + k_on k_b / (k_off + k_b)
s = √(v² + 4 D k_eff)

c(x) = Q/s · exp(−x / L_down),  x ≥ 0
c(x) = Q/s · exp( x / L_up),    x ≤ 0

L_down = (s + v) / (2 k_eff)      L_up = 2D / (s + v)      L_down · L_up = D / k_eff = λ₀²
Pe = v λ₀ / D
```

The forms avoid the cancellation in `s − v` at strong flow. Downstream mass
fraction is `L_down / (L_down + L_up)`. Total free amount is `Q / k_eff` for every
flow (mass balance).

### Consequences

1. **Flow does not change how much EV signal exists, only where it is.** The
   product `L_down · L_up = λ₀²` is fixed, so flow stretches the field downstream
   by exactly the factor it compresses it upstream.
2. **Purely reversible binding (`k_b = 0`) does not change the free steady
   profile at all.** It scales total (free + bound) signal uniformly by
   `R = 1 + k_on/k_off` and, in the fast-exchange limit, slows the approach to
   steady state by the same factor (`τ = R / k_eff`). This is consistent with
   Sariano's observation that binding increases accumulation of total EV
   signal. A measured profile of total signal therefore cannot distinguish
   reversible binding from no binding at steady state; a transient or a
   bound/free separation can.
3. **Binding changes the length scale only if bound EVs are lost.** Then it acts
   as extra free-phase loss `k_on k_b / (k_off + k_b)` and shortens λ₀ like any
   other uptake. For hormone effects this adds a third range-changing route,
   alongside uptake and diffusion.

## Numerical verification

`tests/test_advection_binding.py`:

| Check | Result |
| --- | --- |
| Independent central-difference steady solve (Thomas algorithm), D = 100 µm²/min, v = 36 µm/min, k = 0.25/min, max. error within 150 µm relative to `c(0)` | 3.9 × 10⁻³ (h = 1 µm), 9.8 × 10⁻⁴ (0.5 µm), 2.4 × 10⁻⁴ (0.25 µm): second-order convergence |
| ODE residual of the closed form away from the source | < 10⁻⁵ relative |
| Mass balance, integrated free amount vs `Q/k` | < 10⁻³ |
| Pe → 0 | recovers `λ₀`, `c(0) = Q/(2√(Dk))` and the planar threshold reach of `reach.perturbed_reach` |
| Strong flow (Pe ~ 10⁸) | `L_down → v/k`, `L_up → D/v` without cancellation |
| Fast exchange, well-mixed compartment | slow eigenvalue → `k/R` |
| Bound-loss mass balance | `k·free + k_b·bound = Q` |

## What the evidence now implies

`vesiclescope evidence synthesize` combines the Colombo length scale
λ₀ = 16.8–24.7 µm, the in-tissue flow 0.6 µm/s (36 µm/min), and EV diffusion
between the ECM FRAP value (228 µm²/min) and the free-solution bound
(394 µm²/min). Loss is taken as the value the no-flow fit implies, `k = D/λ₀²`.

| λ₀ [µm] | D [µm²/min] | Pe | L_down [µm] | L_up [µm] | Flow tolerated by the tail bound [µm/s] |
| --- | --- | --- | --- | --- | --- |
| 16.8 | 394 | 1.5 | 34 | 8.3 | 0.65 |
| 16.8 | 228 | 2.7 | 50 | 5.6 | 0.38 |
| 24.7 | 394 | 2.3 | 65 | 9.4 | 0.23 |
| 24.7 | 228 | 3.9 | 102 | 6.0 | 0.13 |
| 24.7 | 9 (Lenzini-type hydrogel, Sariano's lower simulation value) | 99 | 2441 | 0.25 | 0.005 |

"Flow tolerated" is the speed at which more than 5% of the signal along the
flow axis lies beyond 100 µm, the published Colombo bound.

Interpretation, conditional on the steady linear model:

- At 0.6 µm/s with D at or below the ECM FRAP value, the steady field would be
  strongly one-sided (90–95% downstream) and would violate the Colombo tail
  bound along the flow axis.
- The landmarks therefore tolerate a flow-axis Péclet number of roughly 0.9–1.7.
  With D ≤ 228 µm²/min that is ≤ 0.13–0.38 µm/s, below the ear-chamber value.
- That is compatible with tumour physiology: interstitial pressure is elevated
  and nearly uniform in the tumour interior (Boucher 1990), so interior flow is
  expected to be low. The HeLa xenograft measurements may have sampled such a
  low-flow region. This is a hypothesis to check, not a result.
- The more hindered EV mobility is, the stricter this becomes. The Colombo
  landmarks and strong hindrance (D ~ 10 µm²/min) can only coexist if local flow
  is close to zero.

The flow-axis observable is a worst case. The next section quantifies the
direction-averaged case.

## Direction-averaged signal in sections (#156)

A radial profile in a tissue section averages over directions. For a point
source in uniform flow with first-order loss the steady fields are exact:

```text
3D:        c ∝ exp(a x) · exp(−β r) / r
2D slab:   c ∝ exp(a x) · K0(β r)
a = v / 2D,  β = √(a² + k/D)
```

Averaging `exp(a r cos θ)` over the in-plane angle gives `I0(a r)`. With the
ring weight `r`:

| Observation | In-plane radial signal | Total |
| --- | --- | --- |
| 3D section containing the flow axis | `exp(−β r) I0(a r)` | `1/√(β² − a²) = λ₀` |
| 3D section across the flow | `exp(−β r)` | `1/β` |
| 2D slab, in-plane flow | `r K0(β r) I0(a r)` | `1/(β² − a²) = λ₀²` |

Without flow these reduce to the existing planar/spherical-section exponential
and to the circular-donor slab profile with vanishing radius (tested).
A section across the flow sees no stretching at all; flow only adds loss
(`β > 1/λ₀`), so the profile looks **more** confined. Sections at other angles
lie between the two 3D cases.

Implementation: `angle_averaged_fraction_beyond` and
`max_velocity_for_angle_averaged_tail_bound` in
`vesiclescope.analysis.advection`. `exp(−x) I0(x)` uses the periodic integral
representation (trapezoidal rule) below x = 50 and the large-argument series
above. The radial tail integral uses composite 16-point Gauss–Legendre on
geometric panels.

Verification (`tests/test_angle_averaged_flow.py`):

- `I0` against reference values and the large-argument asymptote (≤ 10⁻¹⁰);
- no-flow limits against the existing geometries (≤ 10⁻⁷);
- an independent oracle integrates the un-averaged field over the plane
  (256-point angle rule, Simpson in r, numerical normalization). It agrees to
  within 1.3 × 10⁻⁷ relative (3D section and slab, v = 10 and 36 µm/min);
- the along-flow tails grow monotonically with flow, and the bisection hits
  the bound.

### Tolerated flow for the Colombo tail bound

Each geometry uses the length scale inferred under its own no-flow model: the
planar/spherical-section λ₀ = 24.7 µm for the 3D section, and the point-source
slab λ₀ = 14.7 µm (circular-donor slab inference with radius → 0).

| Observation | D [µm²/min] | Tolerated flow [µm/s] | Tail beyond 100 µm at 0.6 µm/s |
| --- | --- | --- | --- |
| flow axis (1D) | 228–394 | 0.13–0.23 | 0.19–0.36 |
| 3D section containing the flow | 228–394 | 0.22–0.38 | 0.09–0.17 |
| 2D slab, in-plane flow | 228–394 | 0.47–0.81 | 0.03–0.08 |
| 3D section across the flow | any | any | < 0.003 |

(1D values here are for λ₀ = 24.7 µm only; the synthesis range in the table
above also covers the slab λ.)

Direction averaging raises the tolerated flow by about 1.6× over the flow-axis
worst case for the same λ₀. In 3D tissue sectioned along the flow, the
landmarks still require local flow below about 0.4 µm/s at D ≥ ECM FRAP, so
the qualitative conclusion stands. Two things weaken it:

- the section orientation relative to the local flow is unknown; sections not
  containing the flow axis tolerate more, and one across the flow tolerates any
  flow;
- the thin-slab idealization tolerates up to 0.8 µm/s.

Without the orientation of sections relative to the flow or the raw
per-direction data, the public landmarks cannot exclude 0.6 µm/s. They only make it unlikely for 3D tissue
sectioned along the flow.

## Limitations

- Steady state, uniform flow, linear loss and linear (unsaturated) binding.
- 1D, or point sources in 2D/3D. No closed form for a finite donor under flow
  is implemented; point sources approximate donors small compared with λ₀.
- Binding rate constants are not identifiable from Sariano's data and are not
  provided as defaults. Every value is a caller input.
- ECM FRAP diffusivity is from a reconstituted hydrogel, not tissue.
- The ear-chamber flow is from rabbit normal and neoplastic tissue, not from
  the Colombo HeLa xenografts.
- The BioFVM runner does not yet include advection or binding. Spatial
  simulations under flow remain out of scope until a requirement justifies
  extending the engine (or adopting one that supports advection).

## Reproduce

```bash
python -m unittest tests.test_advection_binding tests.test_angle_averaged_flow -v
vesiclescope evidence synthesize
```
