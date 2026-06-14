# Agent Guard Contract

The agent guard prevents an AI or automation workflow from compounding beyond an
artifact's validated claim ceiling.

## Controlled Actions

- assert fact
- summarize
- draft
- propose
- write file
- edit repository
- call tool
- publish
- promote memory
- trigger automation
- act autonomously

## Minimal Rule

```text
The agent may observe or draft below the claim ceiling.
The agent may not compound beyond the claim ceiling.
The agent may not write durable state without guard permission.
```

## Memory Promotion

Before memory promotion, require:

- candidate memory declared
- source artifact identified
- evidence level declared
- claim ceiling calculated
- missing gates checked
- validation report pass
- human authorization if needed

## Boundary

The validator does not make an AI system safe. It blocks structurally invalid,
overclaimed, conflict-bearing, under-audited, or unauthorized propagation.
