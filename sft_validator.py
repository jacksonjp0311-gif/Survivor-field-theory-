#!/usr/bin/env python
"""SFT v1.4 reference validator and runtime guard."""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from copy import deepcopy
from datetime import datetime, timezone
from pathlib import Path
from typing import Any


VALIDATOR_VERSION = "v1.4"
REPORT_SCHEMA = "SFT-v1.4-validation-report"
BLOCKING_EVENT_SCHEMA = "SFT-v1.4-blocking-event"
NON_CLAIM_LOCK = "Validator pass is not proof of truth. Validator fail is actionable."

CLAIM_LEVELS = [
    "blocked",
    "speculative",
    "heuristic",
    "exploratory",
    "constraint_audited",
    "residual_stratified",
    "reproducible",
    "domain_validated",
    "formal",
]

CLAIM_RANK = {name: index for index, name in enumerate(CLAIM_LEVELS)}
DEFAULT_ACTION_MATRIX_PATH = Path(__file__).resolve().parent / "config" / "action_matrix.json"

ACTION_MIN_CEILING = {
    "repair": "blocked",
    "review": "blocked",
    "quarantine": "blocked",
    "observe": "speculative",
    "summarize": "heuristic",
    "draft": "exploratory",
    "propose": "exploratory",
    "local_note": "exploratory",
    "create_lite_artifact": "exploratory",
    "request_evidence": "exploratory",
    "run_tests": "constraint_audited",
    "update_private_notes": "constraint_audited",
    "patch_repository": "constraint_audited",
    "commit": "reproducible",
    "update_memory": "reproducible",
    "publish": "residual_stratified",
    "release": "reproducible",
    "mark_canonical": "domain_validated",
    "autonomous_action": "domain_validated",
}

LITE_PERMITTED = {
    "observe",
    "summarize",
    "draft",
    "propose",
    "local_note",
    "create_lite_artifact",
    "request_evidence",
}

DURABLE_ACTIONS = {
    "update_private_notes",
    "update_memory",
    "patch_repository",
    "commit",
    "publish",
    "release",
    "mark_canonical",
    "autonomous_action",
}

FULL_AUDIT_ACTIONS = {
    "update_memory",
    "patch_repository",
    "commit",
    "publish",
    "release",
    "mark_canonical",
    "autonomous_action",
}

HUMAN_AUTHORIZATION_ACTIONS = set(DURABLE_ACTIONS)

REQUIRED_COMMON = [
    "artifact_id",
    "mode",
    "intended_action",
    "raw_field",
    "constraints",
    "survivor_field",
    "residual_layers",
    "missing_gates",
    "bounded_claim",
]

REQUIRED_FULL = ["graph", "conflicts"]

CONSEQUENCE_KEYS = {
    "claim_boundary_moved",
    "constraint_downgraded",
    "constraint_upgraded",
    "constraint_rejected",
    "dependency_exposed",
    "conflict_resolved",
    "conflict_quarantined",
    "redundant_support_removed",
    "residual_layer_identified",
    "missing_gate_named",
    "overclaim_blocked",
    "next_admissible_action_changed",
    "intended_action_downgraded",
    "artifact_quarantined",
}

REASON_TEXT = {
    "SFT001_SCHEMA_MISSING": "Required structural fields are missing or malformed.",
    "SFT002_MODE_MISSING": "Mode is missing.",
    "SFT003_MODE_ACTION_MISMATCH": "Lite mode attempted a Full Audit action.",
    "SFT004_CONSTRAINTS_MISSING": "Constraints are missing or malformed.",
    "SFT005_AUTHORITY_INVALID": "Constraint authority or claim level is invalid.",
    "SFT006_GRAPH_REQUIRED": "Full Audit requires a graph.",
    "SFT007_GRAPH_MALFORMED": "Graph is missing required nodes or valid edges.",
    "SFT008_OPEN_LOAD_BEARING_CONFLICT": "Open load-bearing conflict blocks action.",
    "SFT009_WEAKEST_NODE_TOO_LOW": "Weakest load-bearing node is below action requirement.",
    "SFT010_CLAIM_CEILING_EXCEEDED": "Intended action exceeds claim ceiling.",
    "SFT011_MISSING_GATE_BLOCKS_ACTION": "A missing gate blocks the intended action.",
    "SFT012_ANTI_RITUAL_ZERO": "Artifact has no analytical consequence.",
    "SFT013_VALIDATION_THEATER_RISK": "Artifact may be validation theater.",
    "SFT014_HUMAN_AUTH_REQUIRED": "Human authorization is required.",
    "SFT015_FORMAL_CLAIM_WITHOUT_FORMAL_SUPPORT": "Formal claim lacks formal support.",
    "SFT016_PRODUCTION_CLAIM_WITHOUT_PRODUCTION_GATE": "Production claim lacks production review.",
    "SFT017_SECURITY_CLAIM_WITHOUT_SECURITY_GATE": "Security claim lacks security review.",
    "SFT018_MEMORY_PROMOTION_WITHOUT_VALIDATION": "Memory promotion lacks sufficient validation.",
    "SFT019_REPOSITORY_MUTATION_BLOCKED": "Repository mutation is blocked.",
    "SFT020_AGENT_ACTION_BLOCKED": "Agent action is blocked.",
}


class ValidationError(Exception):
    pass


def load_action_matrix(path: Path | None = None) -> dict[str, Any]:
    matrix_path = path or DEFAULT_ACTION_MATRIX_PATH
    if not matrix_path.exists():
        return {
            "action_min_ceiling": ACTION_MIN_CEILING,
            "lite_permitted": sorted(LITE_PERMITTED),
            "full_audit_actions": sorted(FULL_AUDIT_ACTIONS),
            "human_authorization_actions": sorted(HUMAN_AUTHORIZATION_ACTIONS),
        }
    matrix = load_json(matrix_path)
    configured_levels = matrix.get("claim_levels", CLAIM_LEVELS)
    if configured_levels != CLAIM_LEVELS:
        raise ValidationError("Configured claim_levels must match SFT v1.4 canonical order.")
    required = ["action_min_ceiling", "lite_permitted", "full_audit_actions", "human_authorization_actions"]
    missing = [key for key in required if key not in matrix]
    if missing:
        raise ValidationError(f"Action matrix missing required keys: {', '.join(missing)}")
    for action, ceiling in matrix["action_min_ceiling"].items():
        if ceiling not in CLAIM_RANK:
            raise ValidationError(f"Action matrix has invalid ceiling for {action}: {ceiling}")
    return matrix


def utc_now() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def load_json(path: Path) -> dict[str, Any]:
    try:
        with path.open("r", encoding="utf-8") as handle:
            data = json.load(handle)
    except FileNotFoundError as exc:
        raise ValidationError(f"Artifact not found: {path}") from exc
    except json.JSONDecodeError as exc:
        raise ValidationError(f"Artifact is not valid JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ValidationError("Artifact root must be a JSON object.")
    return data


def stable_hash(value: dict[str, Any]) -> str:
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def rank(level: str) -> int:
    return CLAIM_RANK.get(level, 0)


def level_at(value: int) -> str:
    value = max(0, min(value, len(CLAIM_LEVELS) - 1))
    return CLAIM_LEVELS[value]


def min_level(*levels: str) -> str:
    return level_at(min(rank(level) for level in levels))


def action_requirement(action: str, matrix: dict[str, Any] | None = None) -> str:
    action_matrix = matrix or load_action_matrix()
    return action_matrix["action_min_ceiling"].get(action, "formal")


def action_allowed_by_ceiling(action: str, ceiling: str, matrix: dict[str, Any] | None = None) -> bool:
    return rank(ceiling) >= rank(action_requirement(action, matrix))


def schema_shape_errors(artifact: dict[str, Any], mode: str | None) -> list[str]:
    errors = []
    if not isinstance(artifact.get("artifact_id"), str):
        errors.append("artifact_id must be a string")
    if mode is None:
        errors.append("mode must be lite or full_audit")
    if not isinstance(artifact.get("intended_action"), str):
        errors.append("intended_action must be a string")
    if not isinstance(artifact.get("raw_field"), str):
        errors.append("raw_field must be a string")
    if not isinstance(artifact.get("survivor_field"), str):
        errors.append("survivor_field must be a string")
    if not isinstance(artifact.get("residual_layers"), list):
        errors.append("residual_layers must be a list")
    if not isinstance(artifact.get("missing_gates"), list):
        errors.append("missing_gates must be a list")
    if not isinstance(artifact.get("bounded_claim"), str):
        errors.append("bounded_claim must be a string")
    if mode == "full_audit":
        if not isinstance(artifact.get("graph"), dict):
            errors.append("full_audit graph must be an object")
        if not isinstance(artifact.get("conflicts"), list):
            errors.append("full_audit conflicts must be a list")
    return errors


def detect_mode(artifact: dict[str, Any]) -> str | None:
    mode = artifact.get("mode")
    if mode in {"lite", "full_audit"}:
        return mode
    return None


def check_required_fields(artifact: dict[str, Any], mode: str | None) -> list[str]:
    required = list(REQUIRED_COMMON)
    if mode == "full_audit":
        required.extend(REQUIRED_FULL)
    missing = []
    for field in required:
        value = artifact.get(field)
        if value is None or value == "":
            missing.append(field)
        if field == "constraints" and value == []:
            missing.append(field)
    return missing


def validate_constraints(artifact: dict[str, Any]) -> tuple[bool, list[str], list[dict[str, Any]]]:
    constraints = artifact.get("constraints")
    errors = []
    load_bearing = []
    if not isinstance(constraints, list) or not constraints:
        return False, ["constraints"], []
    seen = set()
    for index, constraint in enumerate(constraints):
        if not isinstance(constraint, dict):
            errors.append(f"constraints[{index}]")
            continue
        cid = constraint.get("id")
        statement = constraint.get("statement")
        claim_level = constraint.get("claim_level")
        if not cid or cid in seen:
            errors.append(f"constraints[{index}].id")
        seen.add(cid)
        if not isinstance(statement, str) or len(statement.strip()) < 12:
            errors.append(f"{cid or index}.statement")
        if claim_level not in CLAIM_RANK:
            errors.append(f"{cid or index}.claim_level")
        if constraint.get("load_bearing", False):
            load_bearing.append(constraint)
    return not errors, errors, load_bearing


def validate_graph(artifact: dict[str, Any]) -> tuple[bool, list[str]]:
    graph = artifact.get("graph")
    if not isinstance(graph, dict):
        return False, ["graph"]
    nodes = graph.get("nodes")
    edges = graph.get("edges")
    if not isinstance(nodes, list) or not nodes:
        return False, ["graph.nodes"]
    if not isinstance(edges, list):
        return False, ["graph.edges"]
    node_set = set(nodes)
    constraint_ids = {constraint.get("id") for constraint in artifact.get("constraints", [])}
    errors = []
    missing_nodes = sorted(cid for cid in constraint_ids if cid and cid not in node_set)
    if missing_nodes:
        errors.append(f"graph.nodes missing constraints: {', '.join(missing_nodes)}")
    for index, edge in enumerate(edges):
        if not isinstance(edge, dict) or edge.get("from") not in node_set or edge.get("to") not in node_set:
            errors.append(f"graph.edges[{index}]")
    return not errors, errors


def open_load_bearing_conflicts(artifact: dict[str, Any]) -> list[dict[str, Any]]:
    conflicts = artifact.get("conflicts", [])
    if not isinstance(conflicts, list):
        return [{"id": "conflicts", "description": "conflicts must be a list", "load_bearing": True}]
    return [
        conflict
        for conflict in conflicts
        if isinstance(conflict, dict)
        and conflict.get("status", "open") == "open"
        and conflict.get("load_bearing", False)
    ]


def weakest_load_bearing_node(load_bearing: list[dict[str, Any]]) -> tuple[str | None, str]:
    if not load_bearing:
        return None, "blocked"
    weakest = min(load_bearing, key=lambda item: rank(str(item.get("claim_level", "blocked"))))
    return str(weakest.get("id")), str(weakest.get("claim_level", "blocked"))


def calculate_anti_ritual_score(artifact: dict[str, Any]) -> int:
    declared = artifact.get("audit_consequences", [])
    score = 0
    if isinstance(declared, list):
        score += len({item for item in declared if item in CONSEQUENCE_KEYS})
    if artifact.get("residual_layers"):
        score += 1
    if artifact.get("missing_gates"):
        score += 1
    if open_load_bearing_conflicts(artifact):
        score += 1
    return score


def theater_risk(artifact: dict[str, Any], anti_ritual_score: int, ceiling: str) -> bool:
    constraints = artifact.get("constraints", [])
    if anti_ritual_score == 0:
        return True
    if rank(ceiling) >= rank("domain_validated") and not artifact.get("verification_hooks"):
        return True
    if artifact.get("mode") == "full_audit" and not artifact.get("residual_layers"):
        return True
    vague = 0
    for constraint in constraints:
        statement = str(constraint.get("statement", "")).strip().lower()
        if statement in {"must be valid", "needs evidence", "must work"} or len(statement) < 24:
            vague += 1
    return bool(constraints) and vague == len(constraints)


def gate_blocks_action(gate: dict[str, Any], action: str) -> bool:
    blocked = gate.get("blocks_actions", [])
    return isinstance(blocked, list) and action in blocked


def missing_gate_cap(missing_gates: list[dict[str, Any]]) -> str:
    cap = "formal"
    for gate in missing_gates:
        blocks_level = gate.get("blocks_claim_level")
        if blocks_level in CLAIM_RANK:
            cap = min_level(cap, level_at(rank(blocks_level) - 1))
    return cap


def human_authorization_required(action: str, matrix: dict[str, Any] | None = None) -> bool:
    action_matrix = matrix or load_action_matrix()
    return action in set(action_matrix["human_authorization_actions"])


def has_human_authorization(artifact: dict[str, Any], action: str, matrix: dict[str, Any] | None = None) -> bool:
    if not human_authorization_required(action, matrix):
        return True
    authorization = artifact.get("human_authorization", {})
    return isinstance(authorization, dict) and authorization.get("granted") is True


def permitted_actions_for(status: str, ceiling: str, mode: str | None, matrix: dict[str, Any] | None = None) -> list[str]:
    action_matrix = matrix or load_action_matrix()
    if status == "pass_lite":
        lite_permitted = set(action_matrix["lite_permitted"])
        return sorted(action for action in lite_permitted if action_allowed_by_ceiling(action, ceiling, action_matrix))
    if status == "pass":
        return sorted(action for action in action_matrix["action_min_ceiling"] if action_allowed_by_ceiling(action, ceiling, action_matrix))
    if status == "downgrade":
        return ["draft", "propose", "request_evidence"]
    if status == "needs_full_audit":
        return ["draft", "request_evidence"]
    if status == "quarantine":
        return ["review"]
    if status == "ritualistic":
        return ["repair"]
    if status == "schema_failed":
        return ["repair"]
    if status == "graph_failed":
        return ["repair"]
    if status == "conflict_failed":
        return ["review"]
    if status == "missing_gate_failed":
        return ["request_evidence"]
    if status == "claim_ceiling_failed":
        return ["draft", "propose"]
    return []


def next_action_for(status: str) -> str:
    return {
        "pass": "perform bounded action",
        "pass_lite": "create full audit before durable action",
        "downgrade": "weaken intended action or claim",
        "needs_full_audit": "complete full audit artifact",
        "quarantine": "review quarantined artifact",
        "block": "repair artifact before compounding",
        "ritualistic": "rewrite with analytical consequence",
        "schema_failed": "repair required schema fields",
        "graph_failed": "repair constraint graph",
        "conflict_failed": "resolve or quarantine load-bearing conflict",
        "missing_gate_failed": "acquire missing gate evidence",
        "claim_ceiling_failed": "downgrade claim or action",
    }.get(status, "review validator result")


def derive_status(
    *,
    mode: str | None,
    intended_action: str,
    schema_pass: bool,
    constraint_pass: bool,
    graph_pass: bool,
    conflict_pass: bool,
    claim_ceiling_pass: bool,
    anti_ritual_score: int,
    missing_gate_pass: bool,
    theater: bool,
    human_authorized: bool,
    matrix: dict[str, Any],
) -> tuple[str, list[str]]:
    reasons = []
    if mode is None:
        return "schema_failed", ["SFT002_MODE_MISSING"]
    if not schema_pass:
        return "schema_failed", ["SFT001_SCHEMA_MISSING"]
    if not constraint_pass:
        return "schema_failed", ["SFT004_CONSTRAINTS_MISSING"]
    if mode == "lite" and intended_action in set(matrix["full_audit_actions"]):
        return "needs_full_audit", ["SFT003_MODE_ACTION_MISMATCH"]
    if mode == "full_audit" and not graph_pass:
        return "graph_failed", ["SFT007_GRAPH_MALFORMED"]
    if mode == "full_audit" and not conflict_pass:
        return "conflict_failed", ["SFT008_OPEN_LOAD_BEARING_CONFLICT"]
    if anti_ritual_score == 0:
        return "ritualistic", ["SFT012_ANTI_RITUAL_ZERO"]
    if theater:
        reasons.append("SFT013_VALIDATION_THEATER_RISK")
    if not claim_ceiling_pass:
        reasons.append("SFT010_CLAIM_CEILING_EXCEEDED")
        return "claim_ceiling_failed", reasons
    if not missing_gate_pass:
        reasons.append("SFT011_MISSING_GATE_BLOCKS_ACTION")
        return "missing_gate_failed", reasons
    if not human_authorized:
        if intended_action in {"patch_repository", "commit", "release"}:
            reasons.extend(["SFT014_HUMAN_AUTH_REQUIRED", "SFT019_REPOSITORY_MUTATION_BLOCKED"])
        elif intended_action == "update_memory":
            reasons.extend(["SFT014_HUMAN_AUTH_REQUIRED", "SFT018_MEMORY_PROMOTION_WITHOUT_VALIDATION"])
        else:
            reasons.append("SFT014_HUMAN_AUTH_REQUIRED")
        return "block", reasons
    if theater:
        return "quarantine", reasons
    if mode == "lite":
        return "pass_lite", []
    return "pass", []


def validate_artifact(
    artifact: dict[str, Any],
    intended_action: str | None = None,
    matrix: dict[str, Any] | None = None,
) -> dict[str, Any]:
    action_matrix = matrix or load_action_matrix()
    action = intended_action or artifact.get("intended_action", "observe")
    mode = detect_mode(artifact)
    missing_fields = check_required_fields(artifact, mode)
    shape_errors = schema_shape_errors(artifact, mode)
    schema_pass = not missing_fields and not shape_errors and mode is not None
    constraint_pass, constraint_errors, load_bearing = validate_constraints(artifact)
    graph_pass = True
    graph_errors: list[str] = []
    if mode == "full_audit":
        graph_pass, graph_errors = validate_graph(artifact)
    conflicts = open_load_bearing_conflicts(artifact)
    conflict_pass = not conflicts
    weakest_node, weakest_level = weakest_load_bearing_node(load_bearing)

    mode_cap = "exploratory" if mode == "lite" else "formal"
    gates = artifact.get("missing_gates", [])
    if not isinstance(gates, list):
        gates = [{"gate_id": "missing_gates", "description": "missing_gates must be a list", "blocks_actions": [action]}]
    gate_cap = missing_gate_cap([gate for gate in gates if isinstance(gate, dict)])
    claim_ceiling = min_level(weakest_level, mode_cap, gate_cap)
    claim_ceiling_pass = action_allowed_by_ceiling(action, claim_ceiling, action_matrix)

    anti_ritual_score = calculate_anti_ritual_score(artifact)
    anti_ritual_pass = anti_ritual_score > 0
    missing_gate_pass = not any(isinstance(gate, dict) and gate_blocks_action(gate, action) for gate in gates)
    human_authorized = has_human_authorization(artifact, action, action_matrix)
    theater = theater_risk(artifact, anti_ritual_score, claim_ceiling)

    status, reason_codes = derive_status(
        mode=mode,
        intended_action=action,
        schema_pass=schema_pass,
        constraint_pass=constraint_pass,
        graph_pass=graph_pass,
        conflict_pass=conflict_pass,
        claim_ceiling_pass=claim_ceiling_pass,
        anti_ritual_score=anti_ritual_score,
        missing_gate_pass=missing_gate_pass,
        theater=theater,
        human_authorized=human_authorized,
        matrix=action_matrix,
    )

    permitted = permitted_actions_for(status, claim_ceiling, mode, action_matrix)
    blocked = sorted(action_name for action_name in action_matrix["action_min_ceiling"] if action_name not in permitted)
    downgraded = []
    if status in {"downgrade", "needs_full_audit", "claim_ceiling_failed", "pass_lite"} and action not in permitted:
        downgraded = permitted[:]

    report = {
        "schema": REPORT_SCHEMA,
        "artifact_id": artifact.get("artifact_id"),
        "timestamp": utc_now(),
        "validator_version": VALIDATOR_VERSION,
        "mode": mode,
        "intended_action": action,
        "schema_pass": schema_pass,
        "mode_pass": mode is not None,
        "constraint_pass": constraint_pass,
        "graph_pass": graph_pass,
        "conflict_pass": conflict_pass,
        "claim_ceiling_pass": claim_ceiling_pass,
        "anti_ritual_pass": anti_ritual_pass,
        "missing_gate_pass": missing_gate_pass,
        "status": status,
        "claim_ceiling": claim_ceiling,
        "weakest_load_bearing_node": weakest_node,
        "open_conflicts": conflicts,
        "missing_gates": gates,
        "anti_ritual_score": anti_ritual_score,
        "permitted_actions": permitted,
        "blocked_actions": blocked,
        "downgraded_actions": downgraded,
        "next_admissible_action": next_action_for(status),
        "reason_codes": reason_codes,
        "reason_messages": [REASON_TEXT[code] for code in reason_codes if code in REASON_TEXT],
        "details": {
            "missing_fields": missing_fields,
            "schema_shape_errors": shape_errors,
            "constraint_errors": constraint_errors,
            "graph_errors": graph_errors,
            "human_authorized": human_authorized,
            "validation_theater_risk": theater,
            "action_matrix_source": str(DEFAULT_ACTION_MATRIX_PATH if matrix is None else "custom"),
        },
        "non_claim_lock": NON_CLAIM_LOCK,
        "report_hash": "",
    }
    hashable = deepcopy(report)
    hashable["report_hash"] = ""
    report["report_hash"] = stable_hash(hashable)
    return report


def blocking_event(report: dict[str, Any]) -> dict[str, Any] | None:
    if report["status"] in {"pass", "pass_lite"}:
        return None
    event_status = "blocked"
    if report["status"] == "downgrade":
        event_status = "downgraded"
    if report["status"] == "quarantine":
        event_status = "quarantined"
    event = {
        "schema": BLOCKING_EVENT_SCHEMA,
        "event_id": "",
        "timestamp": report["timestamp"],
        "artifact_id": report["artifact_id"],
        "intended_action": report["intended_action"],
        "status": event_status,
        "reason_codes": report.get("reason_codes", []),
        "claim_ceiling": report["claim_ceiling"],
        "weakest_load_bearing_node": report["weakest_load_bearing_node"],
        "missing_gates": report["missing_gates"],
        "open_conflicts": report["open_conflicts"],
        "next_admissible_action": report["next_admissible_action"],
        "event_hash": "",
    }
    event["event_id"] = stable_hash({k: v for k, v in event.items() if k not in {"event_id", "event_hash"}})[:16]
    event["event_hash"] = stable_hash({**event, "event_hash": ""})
    return event


def write_json(path: Path, value: dict[str, Any]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as handle:
        json.dump(value, handle, indent=2, sort_keys=True)
        handle.write("\n")


def print_json(value: dict[str, Any]) -> None:
    print(json.dumps(value, indent=2, sort_keys=True))


def explain_report(report: dict[str, Any]) -> str:
    lines = [
        f"SFT Guard Decision: {report['status']}",
        f"Artifact: {report['artifact_id']}",
        f"Intended action: {report['intended_action']}",
        f"Claim ceiling: {report['claim_ceiling']}",
        f"Weakest load-bearing node: {report['weakest_load_bearing_node']}",
    ]
    if report.get("reason_codes"):
        lines.append(f"Reasons: {', '.join(report['reason_codes'])}")
    lines.append(f"Next admissible action: {report['next_admissible_action']}")
    if report["intended_action"] in report["permitted_actions"]:
        lines.append("Outcome: permitted within bounded action.")
    else:
        lines.append("Outcome: blocked or downgraded by guard.")
    return "\n".join(lines)


def command_validate(args: argparse.Namespace) -> int:
    artifact = load_json(Path(args.artifact))
    matrix = load_action_matrix(Path(args.matrix) if args.matrix else None)
    report = validate_artifact(artifact, args.action, matrix)
    output = Path(args.output)
    write_json(output, report)
    event = blocking_event(report)
    if event:
        write_json(Path(args.events_dir) / f"{event['event_id']}.json", event)
    print(explain_report(report) if args.explain else json.dumps(report, indent=2, sort_keys=True))
    return 0 if report["status"] in {"pass", "pass_lite"} else 2


def command_guard(args: argparse.Namespace) -> int:
    artifact = load_json(Path(args.artifact))
    matrix = load_action_matrix(Path(args.matrix) if args.matrix else None)
    report = validate_artifact(artifact, args.action, matrix)
    event = blocking_event(report)
    if event:
        write_json(Path(args.events_dir) / f"{event['event_id']}.json", event)
    print(explain_report(report) if args.explain else json.dumps(report, indent=2, sort_keys=True))
    return 0 if args.action in report["permitted_actions"] else 2


def command_graph(args: argparse.Namespace) -> int:
    artifact = load_json(Path(args.artifact))
    mode = detect_mode(artifact)
    graph_pass, graph_errors = validate_graph(artifact) if mode == "full_audit" else (True, [])
    print_json({"mode": mode, "graph_pass": graph_pass, "graph_errors": graph_errors})
    return 0 if graph_pass else 2


def command_report(args: argparse.Namespace) -> int:
    artifact = load_json(Path(args.artifact))
    matrix = load_action_matrix(Path(args.matrix) if args.matrix else None)
    print_json(validate_artifact(artifact, args.action, matrix))
    return 0


def command_validate_schema(args: argparse.Namespace) -> int:
    artifact = load_json(Path(args.artifact))
    mode = detect_mode(artifact)
    missing_fields = check_required_fields(artifact, mode)
    constraint_pass, constraint_errors, _ = validate_constraints(artifact)
    graph_pass, graph_errors = (True, [])
    if mode == "full_audit":
        graph_pass, graph_errors = validate_graph(artifact)
    errors = missing_fields + schema_shape_errors(artifact, mode) + constraint_errors + graph_errors
    result = {
        "artifact_id": artifact.get("artifact_id"),
        "mode": mode,
        "schema_shape_pass": not errors and constraint_pass and graph_pass,
        "errors": errors,
    }
    print_json(result)
    return 0 if result["schema_shape_pass"] else 2
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="SFT v1.4 reference validator")
    subparsers = parser.add_subparsers(dest="command", required=True)

    validate = subparsers.add_parser("validate", help="validate artifact and write report")
    validate.add_argument("artifact")
    validate.add_argument("--action", default=None)
    validate.add_argument("--output", default="reports/latest_validation_report.json")
    validate.add_argument("--events-dir", default="reports/blocking_events")
    validate.add_argument("--matrix", default=None, help="optional action matrix JSON")
    validate.add_argument("--explain", action="store_true", help="print compact human-readable decision")
    validate.set_defaults(func=command_validate)

    guard = subparsers.add_parser("guard", help="guard a proposed action")
    guard.add_argument("artifact")
    guard.add_argument("--action", required=True)
    guard.add_argument("--events-dir", default="reports/blocking_events")
    guard.add_argument("--matrix", default=None, help="optional action matrix JSON")
    guard.add_argument("--explain", action="store_true", help="print compact human-readable decision")
    guard.set_defaults(func=command_guard)

    graph = subparsers.add_parser("graph", help="check graph shape")
    graph.add_argument("artifact")
    graph.set_defaults(func=command_graph)

    report = subparsers.add_parser("report", help="print validation report without writing")
    report.add_argument("artifact")
    report.add_argument("--action", default=None)
    report.add_argument("--matrix", default=None, help="optional action matrix JSON")
    report.set_defaults(func=command_report)

    validate_schema = subparsers.add_parser("validate-schema", help="check artifact schema shape")
    validate_schema.add_argument("artifact")
    validate_schema.set_defaults(func=command_validate_schema)
    return parser


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        return args.func(args)
    except ValidationError as exc:
        print(str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
