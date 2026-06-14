# Survivor Field Theory

**Survivor Field Theory v1.4 Reference Validator and Runtime Guard**

Survivor Field Theory, or SFT, is a framework for deciding what is allowed to
survive a set of constraints. SFT v1.4 turns that framework into a small runtime
guard: artifacts are validated before they are allowed to become claims, commits,
memory, releases, or other durable state.

The central rule is simple:

```text
Validate before action.
Ceiling before claim.
Gate before promotion.
Block before drift.
```

This repository contains a minimal, dependency-free Python implementation of the
SFT v1.4 validator. It is intended as a reference prototype and implementation
standard, not as a production security system.

## Status

```text
Experimental reference implementation.
```

This project is ready to publish as:

- A reference validator prototype
- A minimal implementation of SFT v1.4 guard decisions
- An example artifact pack
- A starting point for repository, agent, memory, and publication gates

This project is not yet:

- A production security guard
- A formal verification system
- A proof engine
- A truth engine
- A replacement for human judgment
- A replacement for empirical, legal, security, or domain-specific review

## Core Idea

A system is not explained by everything that could happen.

It is explained by what survives the constraints.

But constraints must be audited. Constraint networks must be mapped. Claims must
be bounded by the weakest load-bearing node. Artifacts must be checkable.

SFT v1.4 adds the runtime step:

```text
Unchecked compounding must be blockable.
```

The validator does not prove that something is true. It decides whether an
artifact is structurally allowed to support a proposed action.

In practical terms:

```text
No artifact -> no validation.
No validation -> no guard decision.
No guard decision -> no durable action.
No sufficient claim ceiling -> no stronger claim.
No missing-gate clearance -> no promotion.
```

## What This Code Does

The validator loads an SFT artifact, checks its structure, evaluates its declared
mode, calculates a claim ceiling, detects graph and conflict failures, scores
whether the artifact produced real analytical consequence, and returns a guard
decision.

It implements:

- Lite and Full Audit mode detection
- Required field checks
- Lightweight schema-shape validation
- Constraint and authority checks
- Full Audit graph checks
- Open load-bearing conflict detection
- Weakest load-bearing node calculation
- Claim-ceiling calculation
- Anti-ritual consequence scoring
- Missing-gate action blocking
- Action permission matrix generation
- Configurable action matrix loading
- Validation reports with stable hashes
- Blocking event logs for blocked, downgraded, and quarantined outcomes
- Compact human-readable guard explanations

The important behavior is negative-power enforcement:

```text
Validator pass is not proof of truth.
Validator fail is actionable.
```

## Why This Matters

Many reasoning, governance, and AI safety workflows fail at the same point: they
produce advice, but the advice does not control permission.

SFT v1.4 is built around a stricter idea:

```text
A governance protocol becomes real when invalid artifacts cannot compound.
```

An invalid artifact should not become a public claim. A Lite artifact should not
be promoted as a Full Audit. A missing security gate should not become a security
claim. An unresolved load-bearing conflict should not become a release. A weak
artifact should not become durable memory.

This code makes those failures explicit and blockable.

## The Human Element

SFT is not meant to remove human responsibility. It is meant to make human
responsibility harder to bypass.

Human judgment is still required for:

- Choosing the right constraints
- Judging whether evidence is meaningful
- Deciding whether a missing gate has truly been satisfied
- Authorizing repository mutation, publication, release, or memory promotion
- Interpreting the consequences of a blocked action
- Accepting responsibility for durable claims

The validator can say:

- This artifact is malformed
- This action exceeds the claim ceiling
- This missing gate blocks promotion
- This conflict blocks propagation
- This artifact appears ritualistic
- This action requires human authorization

The validator cannot say:

- This is absolutely true
- This is safe in the real world
- This is legally sufficient
- This is secure
- This is production-ready
- This should be trusted without human accountability

The human element is therefore not an afterthought. It is part of the guard.

SFT treats durable action as a responsibility boundary. If a claim is going to be
published, committed, released, promoted to memory, or marked canonical, the
artifact must earn permission and the human must remain accountable for the
authorization.

## The AI Element

SFT v1.4 is especially useful for AI systems because AI agents can compound weak
claims quickly.

Without a runtime guard, an AI workflow can drift:

```text
draft -> summary -> memory -> repo change -> release note -> public claim
```

SFT interrupts that drift by forcing every durable step through a guard decision.

For AI agents, the rule is:

```text
The agent may observe or draft below the claim ceiling.
The agent may not compound beyond the claim ceiling.
The agent may not write durable state without guard permission.
```

Examples:

- A Lite artifact may support a draft, but not a public release.
- A missing proof gate blocks proof language.
- A missing security gate blocks security claims.
- A missing test gate blocks release claims.
- An unresolved load-bearing conflict blocks propagation.
- A zero-consequence artifact is ritualistic and cannot seal.

This makes SFT a practical guard for:

- Agent tool calls
- Repository edits
- Pull request checks
- Release workflows
- Memory promotion
- Public claim generation
- Research-note promotion
- Human-AI review loops

The purpose is not to make the AI authoritative. The purpose is to prevent an AI
system from turning under-validated output into durable state.

## Guard Decision States

The validator emits one primary status:

- `pass`
- `pass_lite`
- `downgrade`
- `needs_full_audit`
- `quarantine`
- `block`
- `ritualistic`
- `schema_failed`
- `graph_failed`
- `conflict_failed`
- `missing_gate_failed`
- `claim_ceiling_failed`

These states map to permitted and blocked actions.

For example:

- `pass_lite` can draft, summarize, propose, and create local notes.
- `needs_full_audit` can request evidence but blocks durable actions.
- `conflict_failed` can support conflict resolution but blocks claim propagation.
- `missing_gate_failed` can acquire evidence but blocks promotion.
- `claim_ceiling_failed` can downgrade the claim but blocks the intended overclaim.

## Claim Ceilings

SFT v1.4 uses claim ceilings to prevent artifacts from claiming more than they
can support.

The ordered ceilings are:

```text
blocked
speculative
heuristic
exploratory
constraint_audited
residual_stratified
reproducible
domain_validated
formal
```

Lite mode is capped at `exploratory`.

Full Audit mode is capped by the weakest load-bearing constraint, missing gates,
graph status, conflicts, anti-ritual score, and human authorization where
required.

The strongest operational rule is:

```text
The weakest validated part of the artifact controls what the system may do next.
```

## Quick Start

Run the test suite:

```powershell
python -m unittest discover tests
```

Validate the repository's own SFT artifact:

```powershell
python sft_validator.py guard artifacts/sft_v1_4_reference_validator.json --action publish --explain
```

Expected result:

```text
SFT Guard Decision: pass
Claim ceiling: residual_stratified
Outcome: permitted within bounded action.
```

Confirm that stronger claims are still blocked:

```powershell
python sft_validator.py guard artifacts/sft_v1_4_reference_validator.json --action release --explain
```

Expected result:

```text
SFT Guard Decision: claim_ceiling_failed
Outcome: blocked or downgraded by guard.
```

Validate an artifact and write a report:

```powershell
python sft_validator.py validate examples/lite_pass.json
```

Guard a specific action:

```powershell
python sft_validator.py guard examples/lite_pass.json --action publish
python sft_validator.py guard examples/full_pass.json --action publish
```

Print a compact human-readable guard decision:

```powershell
python sft_validator.py guard examples/lite_pass.json --action publish --explain
```

Validate artifact shape directly:

```powershell
python sft_validator.py validate-schema examples/full_pass.json
```

Use a custom action matrix:

```powershell
python sft_validator.py guard examples/full_pass.json --action publish --matrix config/action_matrix.json
```

Print graph status:

```powershell
python sft_validator.py graph examples/full_pass.json
```

Print a report without writing files:

```powershell
python sft_validator.py report examples/full_pass.json
```

## What Emerges When You Run It

The repository now validates itself through:

```text
artifacts/sft_v1_4_reference_validator.json
```

That artifact allows bounded publication of this project as an experimental
reference implementation while blocking stronger release, canonical, production,
security, and autonomous-action claims until additional gates are supplied.

The included examples demonstrate the core SFT v1.4 behavior:

```text
Lite artifact + publish action -> needs_full_audit
Full Audit artifact + bounded publish -> pass
Missing release gate + release action -> missing_gate_failed
Open load-bearing conflict -> conflict_failed
Overclaim above ceiling -> claim_ceiling_failed
Zero analytical consequence -> ritualistic
```

### Result Map

```mermaid
flowchart TD
    A["SFT Artifact"] --> B["Validator"]
    B --> C{"Mode"}

    C -->|"Lite"| D["Lite ceiling: exploratory"]
    C -->|"Full Audit"| E["Graph + conflict + gate checks"]

    D --> F{"Intended action"}
    F -->|"draft / propose / local note"| G["pass_lite"]
    F -->|"publish / release / memory / canonical"| H["needs_full_audit"]

    E --> I{"Open load-bearing conflict?"}
    I -->|"yes"| J["conflict_failed"]
    I -->|"no"| K{"Missing gate blocks action?"}

    K -->|"yes"| L["missing_gate_failed"]
    K -->|"no"| M{"Claim exceeds ceiling?"}

    M -->|"yes"| N["claim_ceiling_failed"]
    M -->|"no"| O{"Anti-ritual score > 0?"}

    O -->|"no"| P["ritualistic"]
    O -->|"yes"| Q["pass"]

    H --> R["Next action: complete Full Audit"]
    J --> S["Next action: resolve conflict"]
    L --> T["Next action: acquire evidence"]
    N --> U["Next action: downgrade claim/action"]
    P --> V["Next action: rewrite with consequence"]
    Q --> W["Allow bounded action only"]
```

### Example Outcomes

| Example | Intended Action | Status | Claim Ceiling | What the Guard Does |
| --- | --- | --- | --- | --- |
| `lite_pass.json` | `draft` | `pass_lite` | `exploratory` | Allows exploratory drafting and local notes. |
| `lite_pass.json` | `publish` | `needs_full_audit` | `exploratory` | Blocks publication until Full Audit exists. |
| `full_pass.json` | `publish` | `pass` | `residual_stratified` | Allows bounded publication, blocks stronger promotion. |
| `missing_gate_failed.json` | `release` | `missing_gate_failed` | `reproducible` | Blocks release until test evidence is supplied. |
| `conflict_failed.json` | `publish` | `conflict_failed` | `exploratory` | Blocks propagation until conflict is resolved or quarantined. |
| `claim_ceiling_failed.json` | `publish` | `claim_ceiling_failed` | `constraint_audited` | Blocks overclaim and requires weaker language/action. |
| `ritualistic.json` | `draft` | `ritualistic` | `exploratory` | Blocks seal because the artifact produced no consequence. |

In one verified run, the Full Audit example returned:

```text
status: pass
claim_ceiling: residual_stratified
weakest_load_bearing_node: C2
anti_ritual_score: 8
```

That means the artifact was allowed to support bounded publication, while still
blocking stronger actions such as release, memory promotion, canonical marking,
and autonomous action.

This is the intended result. SFT does not make all successful artifacts maximally
powerful. It gives them only the action permission they earned.

## Artifact Shape

Artifacts are JSON documents. A Lite artifact has this basic shape:

```json
{
  "schema": "SFT-v1.4-artifact",
  "artifact_id": "example",
  "mode": "lite",
  "intended_action": "draft",
  "raw_field": "idea or domain under review",
  "constraints": [
    {
      "id": "C1",
      "statement": "Constraint with consequence",
      "authority": "source_verified",
      "claim_level": "exploratory",
      "load_bearing": true
    }
  ],
  "survivor_field": "what survives the constraints",
  "residual_layers": ["what remains unresolved"],
  "missing_gates": [],
  "bounded_claim": "bounded claim language",
  "audit_consequences": [
    "missing_gate_named",
    "claim_boundary_moved",
    "next_admissible_action_changed"
  ]
}
```

Full Audit artifacts additionally require a graph and conflict list:

```json
{
  "graph": {
    "nodes": ["C1", "C2"],
    "edges": [
      {
        "from": "C1",
        "to": "C2",
        "type": "depends_on"
      }
    ]
  },
  "conflicts": []
}
```

## Repository Layout

```text
Survivor Field Theory/
  README.md
  sft_validator.py
  artifacts/
    sft_v1_4_reference_validator.json
  config/
    action_matrix.json
  docs/
    first_push.md
    agent_guard.md
    repository_guard.md
  schemas/
    sft_artifact_v1_4.schema.json
    sft_lite_v1_4.schema.json
    sft_full_audit_v1_4.schema.json
    sft_validation_report_v1_4.schema.json
  examples/
    lite_pass.json
    full_pass.json
    claim_ceiling_failed.json
    conflict_failed.json
    full_without_graph.json
    missing_gate_failed.json
    ritualistic.json
  reports/
    latest_validation_report.json
    blocking_events/
  tests/
    test_validator.py
```

## Directory

The project is organized around the runtime guard loop:

| Path | Purpose |
| --- | --- |
| `README.md` | Public theory, usage, results chart, and implementation status. |
| `sft_validator.py` | Dependency-free reference validator and CLI. |
| `artifacts/` | Canonical SFT artifacts, including the repo's self-validation artifact. |
| `config/action_matrix.json` | Data-driven action-to-claim-ceiling policy. |
| `docs/first_push.md` | Repo description, first-push message, discoveries, and interconnected geometry. |
| `docs/agent_guard.md` | Contract for AI agent action and memory promotion gates. |
| `docs/repository_guard.md` | Contract for repository mutation, release, and commit gates. |
| `schemas/` | JSON Schema documents for artifacts and validation reports. |
| `examples/` | Passing and failing artifacts that demonstrate guard decisions. |
| `reports/` | Generated validation reports and blocking event logs. |
| `tests/` | Unit tests for validator behavior and guard enforcement. |

## Configuration

The default action matrix lives at:

```text
config/action_matrix.json
```

It defines:

- Canonical claim levels
- Minimum claim ceiling for each action
- Lite-mode permitted actions
- Full Audit actions
- Actions requiring human authorization

This makes the permission layer easier to audit and change without editing core
validator code.

The canonical claim-level order must remain unchanged for SFT v1.4 compatibility.

## Current Enhancements

This evolved version adds several guard-hardening improvements over the first
prototype:

- Permission policy is now data-driven through `config/action_matrix.json`.
- `validate-schema` checks artifact shape directly.
- `guard --explain` prints a short human-readable decision.
- Repository and agent guard contracts are documented in `docs/`.
- Tests now cover schema-shape failure and custom action matrix behavior.
- The repo now contains a self-validation artifact in `artifacts/`.

These changes make the repo more publishable while keeping its claim bounded:
this is still a reference implementation, not a production enforcement system.

## Self-Validation

The self-validation artifact is:

```text
artifacts/sft_v1_4_reference_validator.json
```

It makes a bounded claim:

```text
This repository is publishable as an experimental SFT v1.4 reference validator
that demonstrates negative-power guard behavior for declared artifacts.
```

It also names the residual gaps:

- Repository guard is documented but not yet wired into Git hooks or CI.
- Agent guard is documented but not yet integrated with a live agent runtime.
- Schema checks are lightweight.
- No independent security, production, or formal audit has been performed.

This is the repo applying SFT to itself. The artifact permits bounded publication
and blocks stronger claims until the missing gates are closed.

## Minimal Validation Loop

```text
Anchor
-> Load Artifact
-> Validate Schema
-> Detect Mode
-> Check Mode Requirements
-> Validate Constraint Nodes
-> Validate Constraint Graph
-> Detect Conflicts
-> Identify Load-Bearing Nodes
-> Calculate Weakest Node
-> Calculate Claim Ceiling
-> Score Anti-Ritual Consequence
-> Emit Missing-Gate Report
-> Build Action Permission Matrix
-> Return Guard Decision
-> Permit, Downgrade, Quarantine, or Block
-> Write Validation Report
-> If Permitted, Allow Bounded Action
-> If Blocked, Return Next Admissible Action
-> Promote Only Validated Delta
```

## Design Principle

SFT v1.4 is less a theory of truth than a theory of admissible continuation.

It asks:

```text
Given this artifact, these constraints, this graph, these missing gates, this
claim ceiling, and this intended action, what is allowed to happen next?
```

That question is the runtime boundary.

## Attribution

Survivor Field Theory v1.4 was authored by James Paul Jackson.

X / Twitter: `@unifiedenergy11`

## Non-Claim Lock

```text
Validator pass is not proof of truth.
Validator fail is actionable.
```
