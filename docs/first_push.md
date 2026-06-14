# First Push Description

## Repository Description

Survivor Field Theory v1.4 reference validator: an experimental runtime guard
that maps checkable artifacts to action permission. It validates SFT artifacts,
calculates claim ceilings, detects missing gates, graph failures, conflicts, and
ritualistic validation, then permits, downgrades, quarantines, or blocks the
next action.

Compact description:

```text
Experimental SFT v1.4 runtime guard for blocking invalid artifact propagation.
```

## First Push Message

```text
Initial SFT v1.4 reference validator

This first push introduces a dependency-free Python reference implementation of
Survivor Field Theory v1.4 as a runtime guard.

The repo includes:
- SFT artifact validator and CLI
- Lite and Full Audit validation modes
- Claim-ceiling calculation
- Weakest load-bearing node detection
- Missing-gate reporting
- Conflict and graph checks
- Anti-ritual consequence scoring
- Action permission matrix
- Blocking event logs
- Example passing and failing artifacts
- JSON schemas
- Repository and agent guard contracts
- Self-validation artifact for the repo itself
- Unit tests covering the core guard states

The bounded claim is deliberate:
this repo is publishable as an experimental reference implementation. It does
not prove truth, correctness, safety, security, or production readiness.
```

## What Was Discovered

The main discovery is that SFT becomes operational when validation changes
permission.

Earlier forms of the theory made artifacts checkable. This implementation shows
the next boundary:

```text
Artifact -> Validator -> Report -> Guard Decision -> Action Permission
```

The validator does not certify truth. It controls continuation.

When we ran the examples, the guard behaved as intended:

- Lite artifacts can draft but cannot publish.
- Full Audit artifacts can support bounded publication.
- Missing gates block release or promotion.
- Open load-bearing conflicts block propagation.
- Overclaims fail against the claim ceiling.
- Zero-consequence artifacts are treated as ritualistic.
- The repo's own self-validation artifact permits bounded publish but blocks
  release, canonical marking, and autonomous action.

The strongest practical discovery:

```text
The weakest validated part of the artifact controls what the system may do next.
```

## What Emerges

What emerges is not a truth engine. It is a negative-power governance primitive.

SFT v1.4 becomes a theory of admissible continuation:

```text
Given this artifact, these constraints, this graph, these conflicts, these
missing gates, this claim ceiling, and this intended action, what is allowed to
happen next?
```

That question turns the theory into runtime geometry.

## Interconnected Geometry

The geometry is interconnected through load-bearing dependency:

```text
Raw Field
-> Constraints
-> Constraint Graph
-> Survivor Field
-> Residual Layers
-> Missing Gates
-> Weakest Load-Bearing Node
-> Claim Ceiling
-> Guard Decision
-> Action Permission
-> Bounded Propagation
-> Validated Delta
```

Each layer limits the next layer.

The raw field does not become a claim directly. It must survive constraints.
Constraints do not become authority directly. They must be checked, connected,
and bounded. The graph does not become permission directly. It must expose
conflicts and dependencies. The survivor field does not become durable state
directly. It must pass missing gates and claim-ceiling checks. The guard decision
does not grant unlimited action. It grants only bounded propagation.

This is the interlock:

```text
No valid artifact -> no report.
No report -> no guard decision.
No guard decision -> no action permission.
No sufficient ceiling -> no stronger claim.
No cleared gate -> no promotion.
No bounded propagation -> no validated delta.
```

## Human Alignment

The human remains responsible for authorization, interpretation, and final
accountability.

The validator can block malformed or overclaimed propagation. It cannot replace
human judgment, domain expertise, empirical review, legal review, security
review, or formal proof.

Human authority is therefore not removed. It is made explicit:

```text
No human authorization, no durable authority.
```

## AI Alignment

The AI element is controlled through action boundaries.

An AI agent may draft, summarize, or propose below the claim ceiling. It may not
promote memory, mutate a repository, publish, release, mark canonical, or act
autonomously beyond what the guard permits.

The core AI rule:

```text
The agent may observe or draft below the claim ceiling.
The agent may not compound beyond the claim ceiling.
The agent may not write durable state without guard permission.
```

This is where SFT v1.4 becomes useful for agent workflows: it blocks drift from
weak output into durable state.

## First Public Framing

Use this framing for the first public repo push:

```text
Survivor Field Theory v1.4 is an experimental runtime guard for checkable
artifacts. It does not prove truth. It blocks invalid propagation.

The validator maps artifact structure, constraint strength, graph status,
missing gates, conflicts, anti-ritual consequence, and human authorization into
action permission.

Its purpose is to prevent weak, malformed, under-audited, overclaimed, or
ritualistic artifacts from compounding into durable state.
```

Final compression:

```text
Validate before action.
Ceiling before claim.
Gate before promotion.
Block before drift.
```
