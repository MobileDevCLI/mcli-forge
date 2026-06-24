# Bounded Action API — Index

Every action verb available to AI agents editing the live world. Specs live as `docs/actions/<verb>.md`.

## Phase 0 — Foundation (10 verbs)

### Scene
- [`load_scene`](load_scene.md) — open a USD stage
- [`save_scene`](save_scene.md) — persist current stage to disk
- [`set_skybox`](set_skybox.md) — set scene environment / HDRI
- [`set_ambient_light`](set_ambient_light.md) — set ambient illumination

### Entity
- [`spawn_actor`](spawn_actor.md) — instantiate a prim from an asset
- [`move_actor`](move_actor.md) — translate / rotate an actor
- [`delete_actor`](delete_actor.md) — remove an actor from the scene

### Asset
- [`import_asset`](import_asset.md) — bring an external asset (GLTF / USD / FBX) into the asset registry
- [`place_structure`](place_structure.md) — place a registered structure asset in the scene

### Validation
- [`assert_state`](assert_state.md) — declare a fact about the scene and fail if false

## Phase 1+ — coming online

Phase 2 adds: NPC verbs, voice verbs, dialogue verbs.
Phase 3 adds: vehicle verbs, weapon verbs, terrain-carve verbs.
Phase 4 adds: world growth verbs.

See ROADMAP.md for rollout schedule.

## Adding a new verb

1. Open an RFC in `docs/decisions/D-<id>.md` proposing the verb
2. Once accepted, create `docs/actions/<verb>.md` with the spec
3. Implement in `forge/bridge/handlers/<verb>.py`
4. Add unit tests in `tests/actions/test_<verb>.py`
5. Append to this index
6. Bump `forge/__init__.py` version

## Verb spec template

See `_template.md` in this directory.
