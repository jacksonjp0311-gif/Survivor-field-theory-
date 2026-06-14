# Repository Guard Contract

The repository guard prevents repository mutation when an SFT artifact does not
support the intended action.

## Controlled Actions

- `patch_repository`
- `commit`
- `release`
- `publish`
- `mark_canonical`
- `update_memory`

## Required Inputs

- SFT artifact
- Intended action
- Validation report
- Human authorization for durable actions

## Minimal Rule

```text
A failed SFT validation blocks repository mutation.
```

## Suggested Git Hook

```powershell
python sft_validator.py guard examples/full_pass.json --action commit --explain
```

If the command exits with code `2`, the mutation is blocked.

## Boundary

This reference implementation does not install hooks automatically. It provides
the guard decision that a hook, CI job, or release workflow can enforce.
