import json
import math
import shutil
import sqlite3
import tempfile
import unittest
from pathlib import Path

from vesiclescope.domain import EffectOutcome, EvidenceCategory, ScientificParameter
from vesiclescope.evidence import QuantityValue, export_sqlite, load_evidence
from vesiclescope.evidence.synthesis import synthesize


DATA = Path(__file__).resolve().parents[1] / "vesiclescope" / "evidence" / "data"


class EvidenceRegistryTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.db = load_evidence()

    def test_packaged_registry_loads_and_matches_repository_copy(self) -> None:
        self.assertEqual(load_evidence(DATA), self.db)
        self.assertGreaterEqual(len(self.db.records), 20)

    def test_every_record_is_sourced_and_limited(self) -> None:
        for record in self.db.records:
            self.assertIn(record.source.id, self.db.sources)
            self.assertTrue(record.source.identifier)
            self.assertTrue(record.limitations, record.id)
            self.assertNotEqual(record.evidence, EvidenceCategory.SYNTHETIC_BENCHMARK)

    def test_every_source_is_cited(self) -> None:
        cited = {record.source.id for record in self.db.records} | {
            secondary
            for record in self.db.records
            for secondary in record.extra.get("secondary_sources", ())
        }
        self.assertEqual(cited, set(self.db.sources))

    def test_quantity_converts_to_provenance_parameter(self) -> None:
        parameter = self.db.get("plasma-sev-half-life-mouse").to_scientific_parameter(
            "blood.half_life"
        )
        self.assertIsInstance(parameter, ScientificParameter)
        self.assertEqual(parameter.unit, "min")
        self.assertTrue(parameter.source.identifier.startswith("doi:"))
        self.assertEqual(parameter.context.species, "mouse")

    def test_range_record_has_no_central_parameter(self) -> None:
        with self.assertRaises(ValueError):
            self.db.get("interstitial-flow-velocity-range").to_scientific_parameter("x")

    def test_queries(self) -> None:
        hormones = self.db.effects(tag="hormone")
        self.assertTrue(all(r.kind == "effect" for r in hormones))
        self.assertIn(
            "glucocorticoid-sev-release-neuro2a",
            {r.id for r in self.db.effects(stimulus="cortisol")},
        )
        clearance = self.db.effects(outcome=EffectOutcome.EV_CLEARANCE)
        self.assertEqual([r.id for r in clearance], ["macrophage-depletion-clearance"])
        self.assertEqual(len(self.db.quantities("circulation_half_life")), 4)
        self.assertGreaterEqual(len(self.db.effects(tag="hormone")), 15)

    def test_quantity_value_validation_and_interval(self) -> None:
        self.assertEqual(QuantityValue(central=10.0, sd=2.0).interval(), (6.0, 14.0))
        self.assertEqual(QuantityValue(low=1.0, high=3.0).interval(), (1.0, 3.0))
        with self.assertRaises(ValueError):
            QuantityValue(low=3.0, high=1.0)
        with self.assertRaises(ValueError):
            QuantityValue(sd=1.0, low=0.0, high=1.0)

    def test_registry_rejects_unknown_source_and_unflagged_preprint(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            target = Path(directory)
            shutil.copy(DATA / "sources.json", target / "sources.json")
            records = json.loads((DATA / "records.json").read_text())
            records["records"][0]["source"] = "missing"
            (target / "records.json").write_text(json.dumps(records))
            with self.assertRaises(ValueError):
                load_evidence(target)
            records = json.loads((DATA / "records.json").read_text())
            for item in records["records"]:
                if item["source"] == "glucocorticoid-nsmase2-2025":
                    item["limitations"] = ["Cell-line context."]
            (target / "records.json").write_text(json.dumps(records))
            with self.assertRaisesRegex(ValueError, "preprint"):
                load_evidence(target)

    def test_sqlite_export(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            path = export_sqlite(self.db, Path(directory) / "evidence.db")
            connection = sqlite3.connect(path)
            try:
                count = connection.execute("SELECT COUNT(*) FROM records").fetchone()[0]
                joined = connection.execute(
                    "SELECT r.value_central, s.doi FROM records r JOIN sources s "
                    "ON r.source_id = s.id WHERE r.id = 'plasma-sev-half-life-mouse'"
                ).fetchone()
            finally:
                connection.close()
        self.assertEqual(count, len(self.db.records))
        self.assertEqual(joined, (7.0, "10.1080/20013078.2019.1696517"))


class HalfLifeUnitTests(unittest.TestCase):
    def test_hours_are_converted(self) -> None:
        from vesiclescope.evidence.synthesis import half_life_minutes

        record = load_evidence().get("platelet-mp-half-life-human-annexin")
        central, low, high = half_life_minutes(record)
        self.assertAlmostEqual(central, 348.0)
        self.assertAlmostEqual(low, 108.0)
        self.assertAlmostEqual(high, 1098.0)


class EvidenceSynthesisTests(unittest.TestCase):
    def test_synthesis_numbers(self) -> None:
        result = synthesize()
        self.assertAlmostEqual(result.free_diffusion_micron2_per_min[1], 394.3, delta=0.5)
        self.assertAlmostEqual(result.length_scale_micron[0], 16.8, delta=0.2)
        self.assertAlmostEqual(
            result.mouse_sev_clearance_rate_per_min[1], math.log(2) / 2.0, places=9
        )
        self.assertAlmostEqual(
            result.human_pmp_clearance_rate_per_min[0], math.log(2) / (5.8 * 60), places=9
        )
        hlo, _ = result.required_loss_vs_human_pmp_clearance
        self.assertGreater(hlo, 100.0)
        self.assertTrue(result.ev_exceeds_brain_ecs_width)
        lo, hi = result.required_loss_vs_blood_clearance
        self.assertGreater(lo, 1.0)
        self.assertLess(result.peclet_at_free_diffusion[0], 1.0)
        self.assertGreater(result.peclet_at_free_diffusion[1], 1.0)
        self.assertAlmostEqual(result.ecm_diffusion_micron2_per_min, 228.0, places=6)
        down_lo, down_hi = result.tissue_flow_downstream_length_micron
        up_lo, up_hi = result.tissue_flow_upstream_length_micron
        self.assertGreater(down_lo, result.length_scale_micron[1])
        self.assertLess(up_hi, result.length_scale_micron[0])
        tolerated = result.flow_tolerated_by_tail_bound_micron_per_min
        self.assertAlmostEqual(tolerated[0], 8.05, delta=0.05)
        self.assertLess(tolerated[0], result.tissue_flow_velocity_micron_per_min)
        self.assertIn("ev-ecm-diffusion-frap", result.record_ids)
        section = result.flow_tolerated_section_averaged_micron_per_min
        self.assertGreater(section[0], tolerated[0])
        self.assertAlmostEqual(section[0], 13.2, delta=0.1)
        self.assertLess(section[1], result.tissue_flow_velocity_micron_per_min)
        self.assertEqual(len(result.summary_lines()), 11)


if __name__ == "__main__":
    unittest.main()
