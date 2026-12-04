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
import math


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
