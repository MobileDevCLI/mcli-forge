# Action: load_scene

**Status:** experimental
**Since:** forge-0.0.1
**Authored by:** director-opus-4-7

## Summary

Open a USD stage in Omniverse Kit, making it the active scene for subsequent edits.

## Parameters

| Name | Type | Required | Constraints | Description |
|---|---|---|---|---|
| `path` | `string` | yes | Valid USD file path, relative to `worlds/` or absolute | Path to the `.usd` / `.usda` / `.usdc` file |
| `clear_current` | `bool` | no, default `true` | — | Whether to clear current stage before loading |

## Preconditions

- USD file exists at `path`
- File is valid USD (passes `pxr.Usd.Stage.Open` sanity check)
- Caller has read permission on file

## Postconditions

- Active stage in Kit context is the loaded stage
- `forge-state` publishes new scene metadata to state store
- `forge-eyes` begins capturing viewport at configured rate
- Edit history reset for new scene context

## Quality gates

- `G-action-1` verb declared (this file)
- `G-action-2` params typed correctly
- `G-action-3` file exists, valid USD
- `G-action-4` Kit reports stage loaded

## Failure modes

| Error | When | Recovery |
|---|---|---|
| `ActionError::FileNotFound` | path doesn't exist | check path, list `worlds/` |
| `ActionError::InvalidUSD` | USD parse fails | inspect file, repair via `usdcat` |
| `ActionError::KitNotReady` | Kit not running | start Kit via `forge-bridge serve` |

## Example invocation

```json
{
  "verb": "load_scene",
  "params": {
    "path": "worlds/showroom/main.usda",
    "clear_current": true
  }
}
```

## Example response

```json
{
  "status": "ok",
  "result": {
    "stage_id": "stage-2026-06-24T18:33:01Z",
    "prim_count": 0,
    "default_prim": "/World"
  },
  "duration_ms": 142,
  "gates_passed": ["G-action-1", "G-action-2", "G-action-3", "G-action-4"]
}
```

## Notes

- Loading a new scene invalidates open claims on actors in the prior scene. Builders working in the prior scene must re-acquire claims after a scene switch.
- Kit caches USD prim data — first load is slower, subsequent loads of the same path are faster.
- For very large scenes (Cesium 3D Tiles of full LA), expect longer initial load (~5-30s).
