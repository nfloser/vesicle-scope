"""Steady-state advection-diffusion-loss with reversible ECM binding.

Extends the length-scale backbone in :mod:`vesiclescope.analysis.reach` with
interstitial convection and binding to immobile extracellular-matrix sites.
BioFVM has no advection term, so this layer is analytical.

Model (1D, flow in +x, point/planar source of strength Q at x = 0):

    dc/dt = D c'' - v c' - k c - k_on c + k_off b + Q delta(x)
    db/dt = k_on c - (k_off + k_b) b

``c`` free EVs, ``b`` EVs bound to immobile matrix sites. Binding is
pseudo-first order (sites in excess, ``k_on`` already includes the site
density), which is the model class Sariano et al. 2023
(doi:10.1002/jev2.12323) used. ``k_b`` is loss of bound EVs (internalization
or degradation while bound); it is 0 for purely reversible binding.

At steady state ``b = k_on / (k_off + k_b) c``, so binding acts on the free
phase only as the extra loss ``k_on k_b / (k_off + k_b)``. Purely reversible
binding (``k_b = 0``) therefore changes neither the shape nor the amplitude
of the free steady profile. It scales the total (free + bound) signal by
``1 + k_on / k_off`` and slows the approach to steady state by the same
retardation factor.

The free steady profile is

    c(x) = Q / s * exp(-x / L_down)   for x >= 0
    c(x) = Q / s * exp( x / L_up)     for x <= 0
    s = sqrt(v^2 + 4 D k_eff)
    L_down = (s + v) / (2 k_eff),  L_up = 2 D / (s + v),  L_down L_up = D / k_eff

Both forms avoid the cancellation in ``s - v`` at strong flow.

Everything here is conditional on that model class. Callers supply every
physical value explicitly; nothing in this module is a biological default.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
import math

from vesiclescope.analysis.reach import _scaled_bessel_k


def _real(value: float, field_name: str) -> float:
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        raise TypeError(f"{field_name} must be a real number")
    number = float(value)
    if not math.isfinite(number):
        raise ValueError(f"{field_name} must be finite")
    return number


def _positive(value: float, field_name: str) -> float:
    number = _real(value, field_name)
    if number <= 0.0:
        raise ValueError(f"{field_name} must be finite and positive")
    return number


def _non_negative(value: float, field_name: str) -> float:
    number = _real(value, field_name)
    if number < 0.0:
        raise ValueError(f"{field_name} must be finite and non-negative")
    return number


@dataclass(frozen=True, slots=True)
class ReversibleBinding:
    """Pseudo-first-order binding of free EVs to immobile matrix sites.

    binding_rate_per_min
        ``k_on`` times the (excess, constant) free-site density.
    unbinding_rate_per_min
        ``k_off``. May be 0 only if bound EVs are lost (irreversible capture).
    bound_loss_rate_per_min
        ``k_b``, first-order loss of bound EVs. 0 for purely reversible binding.
    """

    binding_rate_per_min: float
    unbinding_rate_per_min: float
    bound_loss_rate_per_min: float = 0.0

    def __post_init__(self) -> None:
        on = _non_negative(self.binding_rate_per_min, "binding_rate_per_min")
        off = _non_negative(self.unbinding_rate_per_min, "unbinding_rate_per_min")
        lost = _non_negative(self.bound_loss_rate_per_min, "bound_loss_rate_per_min")
        if off + lost <= 0.0:
            raise ValueError(
                "unbinding_rate_per_min and bound_loss_rate_per_min cannot both be 0: "
                "bound EVs would accumulate without a steady state"
            )
        object.__setattr__(self, "binding_rate_per_min", on)
        object.__setattr__(self, "unbinding_rate_per_min", off)
        object.__setattr__(self, "bound_loss_rate_per_min", lost)

    @property
    def bound_to_free_ratio(self) -> float:
        """Steady ``b / c = k_on / (k_off + k_b)``."""

        return self.binding_rate_per_min / (
            self.unbinding_rate_per_min + self.bound_loss_rate_per_min
        )

    @property
    def added_free_loss_rate_per_min(self) -> float:
        """Extra first-order loss of the free phase, ``k_on k_b / (k_off + k_b)``."""

        return self.bound_to_free_ratio * self.bound_loss_rate_per_min


@dataclass(frozen=True, slots=True)
class AdvectiveSteadyState:
    """Steady free-EV field around a source under flow, loss and binding."""

    diffusion_micron2_per_min: float
    velocity_micron_per_min: float
    loss_rate_per_min: float
    effective_loss_rate_per_min: float
    total_to_free_ratio: float
    isotropic_length_scale_micron: float
    peclet_number: float
    downstream_length_scale_micron: float
    upstream_length_scale_micron: float
    source_concentration_per_unit_flux: float

    @property
    def downstream_mass_fraction(self) -> float:
        """Fraction of the steady free amount lying downstream of the source."""

        down = self.downstream_length_scale_micron
        return down / (down + self.upstream_length_scale_micron)

    @property
    def steady_amount_per_unit_flux(self) -> float:
        """Integrated free amount per unit source strength, ``1 / k_eff``."""

        return 1.0 / self.effective_loss_rate_per_min

    @property
    def relaxation_time_min(self) -> float:
        """Approach-to-steady-state time scale ``R / k_eff``.

        Exact for the local-equilibrium limit of purely reversible binding
        (binding exchange much faster than transport and loss). With bound
        loss it is an order-of-magnitude guide only.
        """

        return self.total_to_free_ratio / self.effective_loss_rate_per_min

    def concentration(self, x_micron: float, *, source_flux: float) -> float:
        """Free concentration at signed position ``x`` (``x > 0`` downstream)."""

        x = _real(x_micron, "x_micron")
        flux = _non_negative(source_flux, "source_flux")
        length = (
            self.downstream_length_scale_micron if x >= 0.0 else self.upstream_length_scale_micron
        )
        return flux * self.source_concentration_per_unit_flux * math.exp(-abs(x) / length)

    def total_concentration(self, x_micron: float, *, source_flux: float) -> float:
        """Free plus bound concentration at steady state."""

        return self.total_to_free_ratio * self.concentration(x_micron, source_flux=source_flux)

    def fraction_beyond(self, distance_micron: float) -> float:
        """Fraction of the steady free amount farther than ``distance`` on either side.

        This is the two-sided 1D observable along the flow axis. Directions
        oblique to the flow are stretched less, so for a radially averaged
        measurement it is an upper bound on the effect of flow.
        """

        d = _non_negative(distance_micron, "distance_micron")
        down = self.downstream_mass_fraction
        return down * math.exp(-d / self.downstream_length_scale_micron) + (1.0 - down) * math.exp(
            -d / self.upstream_length_scale_micron
        )

    def threshold_reach_micron(
        self, *, source_flux: float, threshold: float, downstream: bool
    ) -> float:
        """Distance from the source where free concentration falls to ``threshold``."""

        c0 = _non_negative(source_flux, "source_flux") * self.source_concentration_per_unit_flux
        level = _positive(threshold, "threshold")
        if c0 <= level:
            return 0.0
        length = (
            self.downstream_length_scale_micron if downstream else self.upstream_length_scale_micron
        )
        return length * math.log(c0 / level)


def advective_steady_state(
    *,
    diffusion_micron2_per_min: float,
    velocity_micron_per_min: float,
    loss_rate_per_min: float,
    binding: ReversibleBinding | None = None,
) -> AdvectiveSteadyState:
    """Closed-form steady state of the advection-diffusion-loss-binding model.

    ``velocity_micron_per_min`` is the flow speed; its direction defines
    downstream. ``loss_rate_per_min`` is first-order loss of free EVs (uptake,
    clearance, decay). The Péclet number is ``v lambda0 / D`` with the
    no-flow length ``lambda0 = sqrt(D / k_eff)``.
    """

    d = _positive(diffusion_micron2_per_min, "diffusion_micron2_per_min")
    v = _non_negative(velocity_micron_per_min, "velocity_micron_per_min")
    k = _positive(loss_rate_per_min, "loss_rate_per_min")
    if binding is not None and not isinstance(binding, ReversibleBinding):
        raise TypeError("binding must be a ReversibleBinding or None")

    k_eff = k + (binding.added_free_loss_rate_per_min if binding else 0.0)
    ratio = 1.0 + (binding.bound_to_free_ratio if binding else 0.0)
    s = math.sqrt(v * v + 4.0 * d * k_eff)
    lam0 = math.sqrt(d / k_eff)
    return AdvectiveSteadyState(
        diffusion_micron2_per_min=d,
        velocity_micron_per_min=v,
        loss_rate_per_min=k,
        effective_loss_rate_per_min=k_eff,
        total_to_free_ratio=ratio,
        isotropic_length_scale_micron=lam0,
        peclet_number=v * lam0 / d,
        downstream_length_scale_micron=(s + v) / (2.0 * k_eff),
        upstream_length_scale_micron=2.0 * d / (s + v),
        source_concentration_per_unit_flux=1.0 / s,
    )


def max_velocity_for_tail_bound(
    *,
    diffusion_micron2_per_min: float,
    loss_rate_per_min: float,
    distance_micron: float,
    max_fraction_beyond: float,
    binding: ReversibleBinding | None = None,
) -> float | None:
    """Largest flow speed whose steady field keeps the tail below a bound.

    Uses the two-sided flow-axis observable of
    :meth:`AdvectiveSteadyState.fraction_beyond`. Returns ``None`` when the
    bound is already violated without flow. Bisection assumes the tail
    fraction grows monotonically with velocity; this was checked numerically
    for d/lambda0 in 0.05-20 and Pe from 0 to about 4e9 (no violation), and
    ``tests/test_advection_binding.py`` samples it. Precision is relative 1e-12.
    """

    distance = _positive(distance_micron, "distance_micron")
    bound = _positive(max_fraction_beyond, "max_fraction_beyond")
    if bound >= 1.0:
        raise ValueError("max_fraction_beyond must lie in the open interval (0, 1)")

    def tail(velocity: float) -> float:
        return advective_steady_state(
            diffusion_micron2_per_min=diffusion_micron2_per_min,
            velocity_micron_per_min=velocity,
            loss_rate_per_min=loss_rate_per_min,
            binding=binding,
        ).fraction_beyond(distance)

    if tail(0.0) > bound:
        return None
    base = advective_steady_state(
        diffusion_micron2_per_min=diffusion_micron2_per_min,
        velocity_micron_per_min=0.0,
        loss_rate_per_min=loss_rate_per_min,
        binding=binding,
    )
    scale = base.diffusion_micron2_per_min / base.isotropic_length_scale_micron  # v at Pe = 1
    low, high = 0.0, scale
    while tail(high) <= bound:
        low, high = high, 2.0 * high
    while high - low > 1e-12 * high:
        middle = 0.5 * (low + high)
        if tail(middle) <= bound:
            low = middle
        else:
            high = middle
    return low


# --- Direction-averaged signal around a point source (#156) -----------------


class SectionGeometry(str, Enum):
    """Where the steady field of a point source in uniform flow is observed.

    Signal is averaged over the in-plane angle at each radius, as in a radial
    profile measured in a tissue section.

    POINT_SOURCE_3D_SECTION_ALONG_FLOW
        3D tissue, section containing the flow axis.
        c ~ exp(v x / 2D) exp(-beta r) / r.
    POINT_SOURCE_3D_SECTION_ACROSS_FLOW
        3D tissue, section through the source perpendicular to the flow.
        In plane x = 0, so c ~ exp(-beta r) / r: flow only adds loss.
    POINT_SOURCE_2D_SLAB
        Thin slab with in-plane flow. c ~ exp(v x / 2D) K0(beta r).

    beta = sqrt(v^2 / 4D^2 + k / D). Without flow the 3D sections reduce to
    the planar/spherical-section exponential and the slab to the
    circular-donor slab profile with vanishing donor radius.
    """

    POINT_SOURCE_3D_SECTION_ALONG_FLOW = "point_source_3d_section_along_flow"
    POINT_SOURCE_3D_SECTION_ACROSS_FLOW = "point_source_3d_section_across_flow"
    POINT_SOURCE_2D_SLAB = "point_source_2d_slab"


def scaled_bessel_i0(x: float) -> float:
    """exp(-x) * I0(x) for x >= 0.

    For x < 50 uses exp(-x) I0(x) = (1/pi) integral_0^pi exp(x (cos t - 1)) dt
    with the trapezoidal rule (exponentially convergent for this smooth
    periodic integrand). For x >= 50 uses the large-argument expansion
    1/sqrt(2 pi x) * sum_k ((2k-1)!!)^2 / (k! (8x)^k), truncated at 1e-17.
    """

    x = _non_negative(x, "x")
    if x == 0.0:
        return 1.0
    if x >= 50.0:
        term = total = 1.0
        for order in range(1, 40):
            term *= (2 * order - 1) ** 2 / (8.0 * order * x)
            total += term
            if term < 1e-17:
                break
        return total / math.sqrt(2.0 * math.pi * x)
    steps = 200 + int(40.0 * math.sqrt(x))
    h = math.pi / steps
    total = 0.0
    for index in range(steps + 1):
        weight = 0.5 if index in (0, steps) else 1.0
        total += weight * math.exp(x * (math.cos(index * h) - 1.0))
    return total * h / math.pi


def _gauss_legendre(order: int) -> tuple[tuple[float, float], ...]:
    nodes = []
    for i in range(1, order + 1):
        x = math.cos(math.pi * (i - 0.25) / (order + 0.5))
        for _ in range(100):
            p0, p1 = 1.0, x
            for n in range(2, order + 1):
                p0, p1 = p1, ((2 * n - 1) * x * p1 - (n - 1) * p0) / n
            derivative = order * (x * p1 - p0) / (x * x - 1.0)
            step = p1 / derivative
            x -= step
            if abs(step) < 1e-16:
                break
        nodes.append((x, 2.0 / ((1.0 - x * x) * derivative * derivative)))
    return tuple(nodes)


_GAUSS_LEGENDRE_16 = _gauss_legendre(16)


def _integrate_decaying(function, scale_hint: float) -> float:
    """integral_0^inf exp(-s) f(s) ds for smooth, slowly varying f.

    Composite 16-point Gauss-Legendre on geometrically growing panels, refined
    near s = 0 down to ``scale_hint`` where f may vary quickly.
    """

    edges = {0.0, 64.0}
    edges.update(2.0**j for j in range(0, 6))
    start = min(1.0, max(scale_hint, 1e-6))
    while start < 1.0:
        edges.add(start)
        start *= 2.0
    ordered = sorted(edges)
    total = 0.0
    for lo, hi in zip(ordered, ordered[1:]):
        half, mid = 0.5 * (hi - lo), 0.5 * (hi + lo)
        for node, weight in _GAUSS_LEGENDRE_16:
            point = mid + half * node
            total += weight * half * math.exp(-point) * function(point)
    return total


def angle_averaged_fraction_beyond(
    geometry: SectionGeometry,
    *,
    diffusion_micron2_per_min: float,
    velocity_micron_per_min: float,
    loss_rate_per_min: float,
    distance_micron: float,
) -> float:
    """Fraction of the in-plane steady signal farther than ``distance`` from a point source.

    Exact up to quadrature: the angle average of exp(a r cos t) is I0(a r)
    with a = v / 2D, and the in-plane totals are 1/sqrt(beta^2 - a^2) (3D
    section, ring weight cancels 1/r) and 1/(beta^2 - a^2) (slab).
    """

    geometry = SectionGeometry(geometry)
    d = _positive(diffusion_micron2_per_min, "diffusion_micron2_per_min")
    v = _non_negative(velocity_micron_per_min, "velocity_micron_per_min")
    k = _positive(loss_rate_per_min, "loss_rate_per_min")
    r0 = _positive(distance_micron, "distance_micron")
    a = v / (2.0 * d)
    beta = math.sqrt(a * a + k / d)
    if geometry is SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW:
        return math.exp(-beta * r0)
    gap = (k / d) / (beta + a)  # beta - a without cancellation
    prefactor = math.exp(-gap * r0) / gap

    def radius(s: float) -> float:
        return r0 + s / gap

    if geometry is SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW:
        integral = _integrate_decaying(
            lambda s: scaled_bessel_i0(a * radius(s)), scale_hint=1.0
        )
        return min(1.0, math.sqrt(k / d) * prefactor * integral)

    integral = _integrate_decaying(
        lambda s: radius(s)
        * scaled_bessel_i0(a * radius(s))
        * _scaled_bessel_k(0, beta * radius(s)),
        scale_hint=gap * r0,
    )
    return min(1.0, (k / d) * prefactor * integral)


def max_velocity_for_angle_averaged_tail_bound(
    geometry: SectionGeometry,
    *,
    diffusion_micron2_per_min: float,
    loss_rate_per_min: float,
    distance_micron: float,
    max_fraction_beyond: float,
) -> float | None:
    """Largest flow speed keeping the direction-averaged tail below a bound.

    Returns ``None`` if the bound fails without flow and ``math.inf`` for the
    across-flow section, where flow only shortens the in-plane profile.
    Bisection assumes the along-flow tails grow monotonically with velocity
    (sampled in tests).
    """

    geometry = SectionGeometry(geometry)
    bound = _positive(max_fraction_beyond, "max_fraction_beyond")
    if bound >= 1.0:
        raise ValueError("max_fraction_beyond must lie in the open interval (0, 1)")

    def tail(velocity: float) -> float:
        return angle_averaged_fraction_beyond(
            geometry,
            diffusion_micron2_per_min=diffusion_micron2_per_min,
            velocity_micron_per_min=velocity,
            loss_rate_per_min=loss_rate_per_min,
            distance_micron=distance_micron,
        )

    if tail(0.0) > bound:
        return None
    if geometry is SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW:
        return math.inf
    d = _positive(diffusion_micron2_per_min, "diffusion_micron2_per_min")
    k = _positive(loss_rate_per_min, "loss_rate_per_min")
    low, high = 0.0, math.sqrt(d * k)  # v at Pe = 1
    while tail(high) <= bound:
        low, high = high, 2.0 * high
    while high - low > 1e-10 * high:
        middle = 0.5 * (low + high)
        if tail(middle) <= bound:
            low = middle
        else:
            high = middle
    return low
