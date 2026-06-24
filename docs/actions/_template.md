# Action: <verb_name>

**Status:** experimental | stable | deprecated
**Since:** forge-<version>
**Authored by:** <agent-id>

## Summary

One sentence describing what this verb does.

## Parameters

| Name | Type | Required | Constraints | Description |
|---|---|---|---|---|
| `param_name` | `string` | yes | `1-64 chars, ASCII` | What it represents |

## Preconditions

What must be true before this verb can be dispatched.

- Scene loaded
- Asset registry contains `<asset_id>`
- Etc.

## Postconditions

What is guaranteed true after a successful dispatch.

- Entity exists at `<position>`
- Component graph updated
- Etc.

## Quality gates

Which gates run on this verb:

- `G-action-1` verb declared (this file exists, validated)
- `G-action-2` params typed correctly
- `G-action-3` preconditions verified
- `G-action-4` postconditions met
- `<verb-specific-gate>` (if any)

## Failure modes

| Error | When | Recovery |
|---|---|---|
| `ActionError::InvalidParam` | param type or constraint violation | retry with valid params |
| `ActionError::PreconditionFailed` | precondition not met | establish precondition first |
| `ActionError::ExecutionFailed` | underlying Kit operation failed | inspect Kit log |

## Example invocation

```json
{
  "verb": "<verb_name>",
  "params": {
    "param_name": "example_value"
  }
}
```

## Example response

```json
{
  "status": "ok",
  "result": {},
  "duration_ms": 12,
  "gates_passed": ["G-action-1", "G-action-2", "G-action-3", "G-action-4"]
}
```

## Notes

Any non-obvious behavior, performance characteristics, mesh-coordination concerns, etc.
