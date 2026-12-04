"""Direction-averaged steady signal around a point source under flow (#156)."""

from __future__ import annotations

import math
import unittest

from vesiclescope.analysis.advection import (
    SectionGeometry,
    angle_averaged_fraction_beyond,
    max_velocity_for_angle_averaged_tail_bound,
    max_velocity_for_tail_bound,
    scaled_bessel_i0,
)
from vesiclescope.analysis.reach import (
    ReachGeometry,
    bessel_k0,
    cumulative_signal_fraction,
)


def _brute_force_fraction_beyond(
    geometry: SectionGeometry, *, d: float, v: float, k: float, distance: float
) -> float:
    """Independent oracle: integrate the full in-plane field numerically.

    Uses the un-averaged closed-form field, a 256-point periodic rule over the
    in-plane angle (no Bessel I0) and Simpson's rule in r on [0, distance] and
    [distance, r_max]. Normalizes numerically, so it shares no normalization
    with the implementation.
    """

    a = v / (2.0 * d)
    beta = math.sqrt(a * a + k / d)
    r_max = distance + 60.0 / (beta - a)
    nt = 256
    cos_t = [math.cos(2.0 * math.pi * (j + 0.5) / nt) for j in range(nt)]

    def ring(r: float) -> float:
        if r <= 0.0:  # limits: r K0(beta r) -> 0, exp(-beta r) -> 1
            return 0.0 if geometry is SectionGeometry.POINT_SOURCE_2D_SLAB else 1.0
        if geometry is SectionGeometry.POINT_SOURCE_2D_SLAB:
            radial = bessel_k0(beta * r) * r  # concentration times ring weight r
        else:
            radial = math.exp(-beta * r)  # (exp(-beta r) / r) times r
        return radial * sum(math.exp(a * r * c) for c in cos_t) / nt

    def simpson(lo: float, hi: float, n: int = 2000) -> float:
        h = (hi - lo) / n
        total = ring(lo) + ring(hi)
        for i in range(1, n):
            total += (4.0 if i % 2 else 2.0) * ring(lo + i * h)
        return total * h / 3.0

    inside = simpson(0.0, distance)
    beyond = simpson(distance, r_max)
    return beyond / (inside + beyond)


class ScaledBesselI0Tests(unittest.TestCase):
    def test_reference_values(self) -> None:
        # exp(-x) I0(x); I0(1) = 1.2660658777520082, I0(10) = 2815.716628466254
        self.assertAlmostEqual(scaled_bessel_i0(0.0), 1.0, places=14)
        self.assertAlmostEqual(scaled_bessel_i0(1.0), 1.2660658777520082 * math.exp(-1.0), places=13)
        self.assertAlmostEqual(
            scaled_bessel_i0(10.0) / (2815.716628466254 * math.exp(-10.0)), 1.0, places=12
        )
        # Large-x asymptote exp(-x) I0(x) ~ 1/sqrt(2 pi x) (1 + 1/(8x)).
        x = 1e6
        self.assertAlmostEqual(
            scaled_bessel_i0(x) * math.sqrt(2 * math.pi * x), 1.0 + 1.0 / (8 * x), places=10
        )


class AngleAveragedFractionTests(unittest.TestCase):
    def test_no_flow_limits_match_existing_geometries(self) -> None:
        d, k = 100.0, 0.25  # lambda0 = 20
        for distance in (5.0, 20.0, 60.0):
            self.assertAlmostEqual(
                angle_averaged_fraction_beyond(
                    SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW,
                    diffusion_micron2_per_min=d, velocity_micron_per_min=0.0,
                    loss_rate_per_min=k, distance_micron=distance,
                ),
                math.exp(-distance / 20.0),
                places=10,
            )
            self.assertAlmostEqual(
                angle_averaged_fraction_beyond(
                    SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW,
                    diffusion_micron2_per_min=d, velocity_micron_per_min=0.0,
                    loss_rate_per_min=k, distance_micron=distance,
                ),
                math.exp(-distance / 20.0),
                places=12,
            )
            # 2D slab point source = circular donor with vanishing radius.
            slab = 1.0 - cumulative_signal_fraction(
                ReachGeometry.CIRCULAR_DONOR_2D_SLAB, length_scale_micron=20.0,
                distance_micron=distance, donor_radius_micron=1e-9,
            )
            self.assertAlmostEqual(
                angle_averaged_fraction_beyond(
                    SectionGeometry.POINT_SOURCE_2D_SLAB,
                    diffusion_micron2_per_min=d, velocity_micron_per_min=0.0,
                    loss_rate_per_min=k, distance_micron=distance,
                ),
                slab,
                places=7,
            )

    def test_agrees_with_brute_force_plane_integration(self) -> None:
        d, k, distance = 228.0, 228.0 / 20.0**2, 40.0
        for geometry in (
            SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW,
            SectionGeometry.POINT_SOURCE_2D_SLAB,
        ):
            for v in (10.0, 36.0):
                exact = angle_averaged_fraction_beyond(
                    geometry, diffusion_micron2_per_min=d, velocity_micron_per_min=v,
                    loss_rate_per_min=k, distance_micron=distance,
                )
                brute = _brute_force_fraction_beyond(geometry, d=d, v=v, k=k, distance=distance)
                self.assertAlmostEqual(exact, brute, delta=1e-6 * exact, msg=(geometry, v))

    def test_across_flow_section_looks_more_confined(self) -> None:
        d, k = 228.0, 0.5
        no_flow = angle_averaged_fraction_beyond(
            SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW,
            diffusion_micron2_per_min=d, velocity_micron_per_min=0.0,
            loss_rate_per_min=k, distance_micron=50.0,
        )
        flow = angle_averaged_fraction_beyond(
            SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW,
            diffusion_micron2_per_min=d, velocity_micron_per_min=36.0,
            loss_rate_per_min=k, distance_micron=50.0,
        )
        self.assertLess(flow, no_flow)
        beta = math.sqrt((36.0 / (2 * d)) ** 2 + k / d)
        self.assertAlmostEqual(flow, math.exp(-beta * 50.0), places=12)

    def test_averaging_relaxes_the_flow_axis_worst_case(self) -> None:
        d = 228.0
        k = d / 24.7**2
        axis = max_velocity_for_tail_bound(
            diffusion_micron2_per_min=d, loss_rate_per_min=k,
            distance_micron=100.0, max_fraction_beyond=0.05,
        )
        section = max_velocity_for_angle_averaged_tail_bound(
            SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW,
            diffusion_micron2_per_min=d, loss_rate_per_min=k,
            distance_micron=100.0, max_fraction_beyond=0.05,
        )
        assert axis is not None and section is not None
        self.assertGreater(section, axis)
        tail = angle_averaged_fraction_beyond(
            SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW,
            diffusion_micron2_per_min=d, velocity_micron_per_min=section,
            loss_rate_per_min=k, distance_micron=100.0,
        )
        self.assertAlmostEqual(tail, 0.05, places=8)

    def test_along_flow_tail_grows_monotonically(self) -> None:
        values = [
            angle_averaged_fraction_beyond(
                geometry, diffusion_micron2_per_min=100.0, velocity_micron_per_min=v,
                loss_rate_per_min=0.25, distance_micron=60.0,
            )
            for geometry in (
                SectionGeometry.POINT_SOURCE_3D_SECTION_ALONG_FLOW,
                SectionGeometry.POINT_SOURCE_2D_SLAB,
            )
            for v in (0.0, 5.0, 20.0, 50.0, 100.0, 300.0)
        ]
        self.assertEqual(values[:6], sorted(values[:6]))
        self.assertEqual(values[6:], sorted(values[6:]))

    def test_across_flow_tolerates_any_flow(self) -> None:
        self.assertEqual(
            max_velocity_for_angle_averaged_tail_bound(
                SectionGeometry.POINT_SOURCE_3D_SECTION_ACROSS_FLOW,
                diffusion_micron2_per_min=100.0, loss_rate_per_min=0.25,
                distance_micron=100.0, max_fraction_beyond=0.05,
            ),
            math.inf,
        )

    def test_rejects_zero_distance(self) -> None:
        with self.assertRaises(ValueError):
            angle_averaged_fraction_beyond(
                SectionGeometry.POINT_SOURCE_2D_SLAB, diffusion_micron2_per_min=1.0,
                velocity_micron_per_min=1.0, loss_rate_per_min=1.0, distance_micron=0.0,
            )


if __name__ == "__main__":
    unittest.main()
