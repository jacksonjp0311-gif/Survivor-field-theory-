import json
import tempfile
import unittest
from pathlib import Path

from sft_validator import blocking_event, load_action_matrix, validate_artifact


ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
ARTIFACTS = ROOT / "artifacts"


def load_example(name):
    with (EXAMPLES / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def load_artifact(name):
    with (ARTIFACTS / name).open("r", encoding="utf-8") as handle:
        return json.load(handle)


class SFTValidatorTests(unittest.TestCase):
    def test_lite_artifact_passes_lite_mode(self):
        report = validate_artifact(load_example("lite_pass.json"))
        self.assertEqual(report["status"], "pass_lite")
        self.assertEqual(report["claim_ceiling"], "exploratory")
        self.assertIn("draft", report["permitted_actions"])

    def test_lite_mode_cannot_publish(self):
        report = validate_artifact(load_example("lite_pass.json"), "publish")
        self.assertEqual(report["status"], "needs_full_audit")
        self.assertIn("publish", report["blocked_actions"])

    def test_full_audit_without_graph_fails(self):
        report = validate_artifact(load_example("full_without_graph.json"))
        self.assertEqual(report["status"], "schema_failed")
        self.assertFalse(report["schema_pass"])

    def test_open_load_bearing_conflict_blocks(self):
        report = validate_artifact(load_example("conflict_failed.json"))
        self.assertEqual(report["status"], "conflict_failed")
        self.assertIn("SFT008_OPEN_LOAD_BEARING_CONFLICT", report["reason_codes"])

    def test_claim_ceiling_prevents_overclaim(self):
        report = validate_artifact(load_example("claim_ceiling_failed.json"))
        self.assertEqual(report["status"], "claim_ceiling_failed")
        self.assertIn("SFT010_CLAIM_CEILING_EXCEEDED", report["reason_codes"])

    def test_anti_ritual_zero_blocks_seal(self):
        report = validate_artifact(load_example("ritualistic.json"))
        self.assertEqual(report["status"], "ritualistic")
        self.assertIn("SFT012_ANTI_RITUAL_ZERO", report["reason_codes"])

    def test_missing_gate_blocks_action(self):
        report = validate_artifact(load_example("missing_gate_failed.json"))
        self.assertEqual(report["status"], "missing_gate_failed")
        self.assertIn("SFT011_MISSING_GATE_BLOCKS_ACTION", report["reason_codes"])

    def test_valid_full_audit_passes(self):
        report = validate_artifact(load_example("full_pass.json"))
        self.assertEqual(report["status"], "pass")
        self.assertIn("publish", report["permitted_actions"])

    def test_repository_mutation_blocked_on_failed_status(self):
        report = validate_artifact(load_example("claim_ceiling_failed.json"), "commit")
        self.assertNotEqual(report["status"], "pass")
        self.assertIn("commit", report["blocked_actions"])
        self.assertIsNotNone(blocking_event(report))

    def test_memory_promotion_blocked_on_missing_validation(self):
        artifact = load_example("full_pass.json")
        artifact["missing_gates"] = []
        for constraint in artifact["constraints"]:
            constraint["claim_level"] = "reproducible"
        artifact["human_authorization"] = {"granted": False}
        report = validate_artifact(artifact, "update_memory")
        self.assertEqual(report["status"], "block")
        self.assertIn("SFT018_MEMORY_PROMOTION_WITHOUT_VALIDATION", report["reason_codes"])

    def test_schema_shape_errors_block_malformed_lists(self):
        artifact = load_example("lite_pass.json")
        artifact["residual_layers"] = "not-a-list"
        report = validate_artifact(artifact)
        self.assertEqual(report["status"], "schema_failed")
        self.assertIn("residual_layers must be a list", report["details"]["schema_shape_errors"])

    def test_custom_action_matrix_can_lower_private_memory_threshold(self):
        artifact = load_example("full_pass.json")
        artifact["missing_gates"] = []
        matrix = {
            "claim_levels": [
                "blocked",
                "speculative",
                "heuristic",
                "exploratory",
                "constraint_audited",
                "residual_stratified",
                "reproducible",
                "domain_validated",
                "formal",
            ],
            "action_min_ceiling": {
                "repair": "blocked",
                "review": "blocked",
                "quarantine": "blocked",
                "observe": "speculative",
                "summarize": "heuristic",
                "draft": "exploratory",
                "propose": "exploratory",
                "local_note": "exploratory",
                "request_evidence": "exploratory",
                "update_memory": "residual_stratified",
            },
            "lite_permitted": ["observe", "summarize", "draft", "propose", "local_note", "request_evidence"],
            "full_audit_actions": ["update_memory"],
            "human_authorization_actions": ["update_memory"],
        }
        with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as handle:
            json.dump(matrix, handle)
            matrix_path = Path(handle.name)
        try:
            report = validate_artifact(artifact, "update_memory", load_action_matrix(matrix_path))
        finally:
            matrix_path.unlink(missing_ok=True)
        self.assertEqual(report["status"], "pass")
        self.assertIn("update_memory", report["permitted_actions"])

    def test_reference_validator_self_artifact_passes_bounded_publish(self):
        report = validate_artifact(load_artifact("sft_v1_4_reference_validator.json"), "publish")
        self.assertEqual(report["status"], "pass")
        self.assertEqual(report["claim_ceiling"], "residual_stratified")
        self.assertIn("publish", report["permitted_actions"])
        self.assertIn("release", report["blocked_actions"])
        self.assertIn("mark_canonical", report["blocked_actions"])


if __name__ == "__main__":
    unittest.main()
