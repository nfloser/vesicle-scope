"""Steady-state advection-diffusion-loss with reversible ECM binding (#150)."""

from __future__ import annotations

import math
import unittest

from vesiclescope.analysis.advection import (
    ReversibleBinding,
    advective_steady_state,
    max_velocity_for_tail_bound,
)
from vesiclescope.analysis.reach import perturbed_reach


def _finite_difference_profile(
    *, diffusion: float, velocity: float, loss: float, flux: float,
    half_width: float, step: float,
) -> tuple[list[float], list[float]]:
    """Independent oracle: central differences, point source, Dirichlet zero ends.

    Solves D c'' - v c' - k c = -Q delta(x) on [-L, L] with the Thomas
    algorithm. Pure Python so core CI keeps no numerical dependency.
    """

    n = int(round(2.0 * half_width / step)) + 1
    xs = [-half_width + i * step for i in range(n)]
    lower = diffusion / step**2 + velocity / (2.0 * step)
    diag = -2.0 * diffusion / step**2 - loss
    upper = diffusion / step**2 - velocity / (2.0 * step)
    rhs = [0.0] * n
    rhs[n // 2] = -flux / step
    # interior unknowns 1..n-2, boundaries are zero
    m = n - 2
    c_prime = [0.0] * m
    d_prime = [0.0] * m
    for i in range(m):
        b = diag - (lower * c_prime[i - 1] if i else 0.0)
        c_prime[i] = upper / b
        d_prime[i] = (rhs[i + 1] - (lower * d_prime[i - 1] if i else 0.0)) / b
    solution = [0.0] * m
    for i in range(m - 1, -1, -1):
        solution[i] = d_prime[i] - (c_prime[i] * solution[i + 1] if i < m - 1 else 0.0)
    return xs, [0.0, *solution, 0.0]


class AdvectiveSteadyStateTests(unittest.TestCase):
    def test_zero_flow_recovers_symmetric_diffusion_length(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=0.0, loss_rate_per_min=0.25
        )
        self.assertAlmostEqual(state.isotropic_length_scale_micron, 20.0)
        self.assertAlmostEqual(state.downstream_length_scale_micron, 20.0)
        self.assertAlmostEqual(state.upstream_length_scale_micron, 20.0)
        self.assertAlmostEqual(state.peclet_number, 0.0)
        self.assertAlmostEqual(state.downstream_mass_fraction, 0.5)
        # Point source on a line: c(0) = Q / (2 sqrt(D k)).
        self.assertAlmostEqual(state.concentration(0.0, source_flux=1.0), 1.0 / (2.0 * 5.0))

    def test_zero_flow_reach_matches_planar_model(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=0.0, loss_rate_per_min=0.25
        )
        c0 = state.concentration(0.0, source_flux=1.0)
        threshold = c0 / 10.0
        planar = perturbed_reach(
            length_scale_micron=20.0, boundary_to_threshold_ratio=10.0,
            release_fold=1.0, loss_fold=1.0, diffusion_fold=1.0,
        )
        self.assertAlmostEqual(
            state.threshold_reach_micron(source_flux=1.0, threshold=threshold, downstream=True),
            planar.baseline_threshold_reach_micron,
        )

    def test_length_scales_match_characteristic_roots(self) -> None:
        d, v, k = 228.0, 36.0, 0.5
        state = advective_steady_state(
            diffusion_micron2_per_min=d, velocity_micron_per_min=v, loss_rate_per_min=k
        )
        s = math.sqrt(v * v + 4.0 * d * k)
        self.assertAlmostEqual(state.downstream_length_scale_micron, 2.0 * d / (s - v), places=9)
        self.assertAlmostEqual(state.upstream_length_scale_micron, 2.0 * d / (s + v), places=9)
        # Product of the two lengths is lambda0^2 = D/k for every flow.
        self.assertAlmostEqual(
            state.downstream_length_scale_micron * state.upstream_length_scale_micron, d / k, places=9
        )

    def test_profile_satisfies_ode_away_from_source(self) -> None:
        d, v, k = 150.0, 30.0, 0.4
        state = advective_steady_state(
            diffusion_micron2_per_min=d, velocity_micron_per_min=v, loss_rate_per_min=k
        )
        h = 1e-3
        for x in (-30.0, -5.0, 5.0, 30.0, 80.0):
            c = state.concentration(x, source_flux=2.0)
            cp = state.concentration(x + h, source_flux=2.0)
            cm = state.concentration(x - h, source_flux=2.0)
            residual = d * (cp - 2 * c + cm) / h**2 - v * (cp - cm) / (2 * h) - k * c
            self.assertLess(abs(residual), 1e-5 * max(c, 1e-12) * k + 1e-9)

    def test_mass_balance_total_equals_source_over_loss(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=50.0, velocity_micron_per_min=40.0, loss_rate_per_min=0.3
        )
        step = 0.05
        total = sum(
            state.concentration(-200.0 + (i + 0.5) * step, source_flux=1.0) * step
            for i in range(int(1500.0 / step))
        )
        self.assertAlmostEqual(total, 1.0 / 0.3, delta=1e-3)
        self.assertAlmostEqual(state.steady_amount_per_unit_flux, 1.0 / 0.3)

    def test_downstream_mass_fraction(self) -> None:
        d, v, k = 50.0, 40.0, 0.3
        state = advective_steady_state(
            diffusion_micron2_per_min=d, velocity_micron_per_min=v, loss_rate_per_min=k
        )
        down = state.downstream_length_scale_micron
        up = state.upstream_length_scale_micron
        self.assertAlmostEqual(state.downstream_mass_fraction, down / (down + up))
        self.assertGreater(state.downstream_mass_fraction, 0.9)

    def test_strong_flow_is_numerically_stable(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=1e-3, velocity_micron_per_min=1e4, loss_rate_per_min=1e-3
        )
        # Pure-convection limit: downstream length v/k, upstream D/v.
        self.assertAlmostEqual(state.downstream_length_scale_micron / 1e7, 1.0, places=9)
        self.assertAlmostEqual(state.upstream_length_scale_micron / 1e-7, 1.0, places=9)

    def test_agrees_with_independent_finite_difference_and_converges(self) -> None:
        d, v, k, q = 100.0, 36.0, 0.25, 1.0
        state = advective_steady_state(
            diffusion_micron2_per_min=d, velocity_micron_per_min=v, loss_rate_per_min=k
        )
        errors = []
        for step in (1.0, 0.5, 0.25):
            xs, cs = _finite_difference_profile(
                diffusion=d, velocity=v, loss=k, flux=q, half_width=600.0, step=step
            )
            error = max(
                abs(c - state.concentration(x, source_flux=q))
                for x, c in zip(xs, cs)
                if abs(x) <= 150.0
            )
            errors.append(error / state.concentration(0.0, source_flux=q))
        # Observed: 3.9e-3, 9.8e-4, 2.4e-4 -> second-order convergence.
        self.assertLess(errors[-1], 5e-4)
        self.assertLess(errors[1], 0.3 * errors[0])
        self.assertLess(errors[2], 0.3 * errors[1])

    def test_fast_exchange_slows_relaxation_by_retardation_factor(self) -> None:
        # Well-mixed compartment: dc/dt = -k c - on c + off b, db/dt = on c - off b.
        # The slow eigenvalue tends to k / (1 + on/off) as exchange speeds up.
        k = 0.25
        for scale in (1e2, 1e4):
            on, off = 7.0 * scale, 1.0 * scale
            trace = -(k + on + off)
            det = k * off
            slow = (-trace - math.sqrt(trace * trace - 4.0 * det)) / 2.0
            state = advective_steady_state(
                diffusion_micron2_per_min=1.0, velocity_micron_per_min=0.0, loss_rate_per_min=k,
                binding=ReversibleBinding(binding_rate_per_min=on, unbinding_rate_per_min=off),
            )
            self.assertAlmostEqual(1.0 / slow, state.relaxation_time_min, delta=1e-3 * 32.0 * 100 / scale)

    def test_threshold_reach_is_zero_below_threshold(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=10.0, loss_rate_per_min=0.25
        )
        c0 = state.concentration(0.0, source_flux=1.0)
        self.assertEqual(
            state.threshold_reach_micron(source_flux=1.0, threshold=2 * c0, downstream=True), 0.0
        )
        down = state.threshold_reach_micron(source_flux=1.0, threshold=c0 / 10, downstream=True)
        up = state.threshold_reach_micron(source_flux=1.0, threshold=c0 / 10, downstream=False)
        self.assertAlmostEqual(down, state.downstream_length_scale_micron * math.log(10.0))
        self.assertAlmostEqual(up, state.upstream_length_scale_micron * math.log(10.0))

    def test_rejects_invalid_inputs(self) -> None:
        with self.assertRaises(ValueError):
            advective_steady_state(
                diffusion_micron2_per_min=0.0, velocity_micron_per_min=1.0, loss_rate_per_min=1.0
            )
        with self.assertRaises(ValueError):
            advective_steady_state(
                diffusion_micron2_per_min=1.0, velocity_micron_per_min=-1.0, loss_rate_per_min=1.0
            )
        with self.assertRaises(ValueError):
            advective_steady_state(
                diffusion_micron2_per_min=1.0, velocity_micron_per_min=1.0, loss_rate_per_min=0.0
            )
        with self.assertRaises(TypeError):
            advective_steady_state(
                diffusion_micron2_per_min=True, velocity_micron_per_min=1.0, loss_rate_per_min=1.0
            )


class TailBoundTests(unittest.TestCase):
    def test_fraction_beyond_without_flow_is_exponential(self) -> None:
        state = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=0.0, loss_rate_per_min=0.25
        )
        self.assertAlmostEqual(state.fraction_beyond(0.0), 1.0)
        self.assertAlmostEqual(state.fraction_beyond(40.0), math.exp(-2.0))

    def test_tail_grows_monotonically_with_flow(self) -> None:
        tails = [
            advective_steady_state(
                diffusion_micron2_per_min=228.0, velocity_micron_per_min=v, loss_rate_per_min=0.4
            ).fraction_beyond(100.0)
            for v in (0.0, 1.0, 5.0, 20.0, 60.0, 200.0, 1000.0)
        ]
        self.assertEqual(tails, sorted(tails))

    def test_max_velocity_hits_the_bound(self) -> None:
        v = max_velocity_for_tail_bound(
            diffusion_micron2_per_min=228.0, loss_rate_per_min=228.0 / 24.7**2,
            distance_micron=100.0, max_fraction_beyond=0.05,
        )
        assert v is not None
        tail = advective_steady_state(
            diffusion_micron2_per_min=228.0, velocity_micron_per_min=v,
            loss_rate_per_min=228.0 / 24.7**2,
        ).fraction_beyond(100.0)
        self.assertAlmostEqual(tail, 0.05, places=9)
        self.assertAlmostEqual(v, 8.05, delta=0.01)

    def test_max_velocity_none_when_bound_violated_without_flow(self) -> None:
        self.assertIsNone(
            max_velocity_for_tail_bound(
                diffusion_micron2_per_min=100.0, loss_rate_per_min=0.01,
                distance_micron=100.0, max_fraction_beyond=0.05,
            )
        )


class ReversibleBindingTests(unittest.TestCase):
    def test_pure_reversible_binding_leaves_free_profile_unchanged(self) -> None:
        unbound = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=20.0, loss_rate_per_min=0.25
        )
        bound = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=20.0, loss_rate_per_min=0.25,
            binding=ReversibleBinding(binding_rate_per_min=7.0, unbinding_rate_per_min=1.0),
        )
        self.assertEqual(bound.effective_loss_rate_per_min, 0.25)
        self.assertAlmostEqual(
            bound.downstream_length_scale_micron, unbound.downstream_length_scale_micron
        )
        for x in (-10.0, 0.0, 40.0):
            self.assertAlmostEqual(
                bound.concentration(x, source_flux=1.0), unbound.concentration(x, source_flux=1.0)
            )
            # Total (free + bound) is a uniform 1 + K scale: 8-fold here.
            self.assertAlmostEqual(
                bound.total_concentration(x, source_flux=1.0),
                8.0 * unbound.concentration(x, source_flux=1.0),
            )
        self.assertAlmostEqual(bound.total_to_free_ratio, 8.0)
        self.assertAlmostEqual(bound.relaxation_time_min, 8.0 / 0.25)

    def test_loss_of_bound_evs_adds_free_phase_loss(self) -> None:
        binding = ReversibleBinding(
            binding_rate_per_min=2.0, unbinding_rate_per_min=1.0, bound_loss_rate_per_min=1.0
        )
        self.assertAlmostEqual(binding.bound_to_free_ratio, 1.0)
        self.assertAlmostEqual(binding.added_free_loss_rate_per_min, 1.0)
        state = advective_steady_state(
            diffusion_micron2_per_min=100.0, velocity_micron_per_min=0.0, loss_rate_per_min=0.25,
            binding=binding,
        )
        self.assertAlmostEqual(state.effective_loss_rate_per_min, 1.25)
        self.assertAlmostEqual(state.isotropic_length_scale_micron, math.sqrt(100.0 / 1.25))
        # Every released EV is eventually lost: free loss + bound loss = Q.
        free_amount = state.steady_amount_per_unit_flux
        bound_amount = free_amount * binding.bound_to_free_ratio
        self.assertAlmostEqual(0.25 * free_amount + 1.0 * bound_amount, 1.0)

    def test_binding_validation(self) -> None:
        with self.assertRaises(ValueError):
            ReversibleBinding(binding_rate_per_min=-1.0, unbinding_rate_per_min=1.0)
        with self.assertRaises(ValueError):
            ReversibleBinding(binding_rate_per_min=1.0, unbinding_rate_per_min=0.0)
        # Irreversible capture is allowed when bound EVs are lost.
        capture = ReversibleBinding(
            binding_rate_per_min=1.0, unbinding_rate_per_min=0.0, bound_loss_rate_per_min=0.5
        )
        self.assertAlmostEqual(capture.added_free_loss_rate_per_min, 1.0)


if __name__ == "__main__":
    unittest.main()
