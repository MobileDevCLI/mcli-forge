# MCLI Forge — Roadmap

## Current phase

**Phase 0 — Foundation** (June 24 2026 → end of week)

Goal: a running Omniverse Kit instance with the Forge bridge listening, AI editing a USD scene from a remote MobileCLI session.

### Phase 0 deliverables

- [x] Repo created (`MobileDevCLI/mcli-forge`)
- [x] AGENTS.md, ARCHITECTURE.md, ROADMAP.md, CONTRIBUTING_AI.md, DECISIONS.md, README.md
- [ ] Cloud sandbox provisioned with Omniverse Kit (Lightning L4 OR NVIDIA Omniverse Cloud OR dedicated RTX VM)
- [ ] `forge/bridge/forge_bridge.py` — Kit extension scaffold, opens socket on :8765
- [ ] `scripts/connect.py` — local CLI that connects from MobileCLI → bridge, sends test command
- [ ] First action verb: `load_scene` — declared in `docs/actions/load_scene.md`, implemented in bridge
- [ ] First Kit smoke test: open empty USD stage, log "MCLI Forge online"
- [ ] CI workflow: lint + unit tests on Python sources
- [ ] First DECISIONS.md entry: D-001 (USD-first substrate)

**Exit criterion:** From the phone, run `mcli-forge ping` → response from the bridge running in cloud Kit instance. Then `mcli-forge dispatch '{"verb": "load_scene", "params": {"path": "test/empty.usda"}}'` → USD scene loaded in Kit.

## Phase 1 — First world (Week 2-4)

Goal: Plant a seed, get a small playable scene in browser/Filament viewer.

- USD scene template: a single block with terrain, sky, ambient light
- Cesium for Omniverse integration: load real LA street block as anchor
- First 10 action verbs implemented and tested:
  - `load_scene`, `save_scene`, `set_skybox`, `set_ambient_light`
  - `spawn_actor`, `move_actor`, `delete_actor`
  - `place_structure`, `import_asset`, `assert_state`
- Vision layer (`forge-eyes`) capturing viewport at 2 Hz
- State layer (`forge-state`) publishing USD diff to SQLite
- Director daemon stub that accepts directives from MobileCLI

**Exit criterion:** Director says "load LA block centered at downtown, add a basic streetlight." Bridge dispatches actions, Kit renders, screenshot returned to phone showing the result.

## Phase 2 — NPCs + voice (Week 5-7)

Goal: First NPC spawns, speaks in Norm Macdonald voice, lip-syncs via Audio2Face.

- Inworld AI integration evaluation (D-005 decision)
- mcli-voice bridge: voice line generated → Audio2Face → applied to NPC
- NPC action verbs: `spawn_npc`, `set_npc_voice`, `set_npc_dialogue`, `play_npc_line`, `set_npc_behavior`
- Basic behavior: stand, walk to point, face player, speak
- First 3 NPCs: Norm Macdonald, Jeremy Clarkson, Mark Normand
- Each with 10 dialogue lines, full Audio2Face animation

**Exit criterion:** Walk up to Norm in the scene, proximity triggers a voice line, his face animates in sync, audio plays in your voice clone.

## Phase 3 — Vehicles + GTA mechanics (Week 8-11)

Goal: Drivable vehicle with realistic physics, GTA-style interaction.

- Vehicle action verbs: `spawn_vehicle`, `set_vehicle_physics`, `mount_vehicle`, `dismount_vehicle`, `set_engine_sound`
- PhysX 5 vehicle controller integration
- Engine sound bridge: clip_intel #121 audio classifier drives RPM → real engine sound playback
- Player controller: walk, jump, drive, look (gamepad + touch + mouse+kb)
- Weapon action verbs: `spawn_weapon`, `equip_weapon`, `fire_weapon`, `apply_damage`
- Tunnel/carving via voxel layer (Cesium static + voxel diggable zones)

**Exit criterion:** Walk to car, enter, drive on real LA streets, hard brake, exit, draw weapon, fire, NPC reacts to gunfire.

## Phase 4 — Forge Showroom vertical slice (Week 12-16)

Goal: A 60-second playable demo of the full system.

- Indoor showroom scene: 3 NPCs on pedestals (Norm, Clarkson, Mark Normand)
- Outdoor LA block: 1 city block, 5 buildings, drivable streets, 4 vehicle spawn points
- Day/night cycle
- 60 FPS on reference Android (Snapdragon 8 Gen 3)
- Director console UI in MobileCLI WebView
- Voice control: speak directives, watch world change

**Exit criterion:** Robert plays it for 10 minutes, doesn't crash, feels alive.

## Phase 5 — Autonomous growth (Week 17-22)

Goal: Studio runs while Robert sleeps. Plant a seed, world grows.

- `forge-director` daemon runs continuously
- Event-driven: player position changes → unexplored regions queued for generation
- Sub-agent specialization:
  - **Architect** — places buildings + interiors
  - **Populator** — spawns NPCs with backstories + voice + behavior
  - **Forester** — plants vegetation
  - **Geologist** — terrain features, caves, tunnels
  - **Quartermaster** — parks vehicles, places props
  - **Writer** — fills signage, posters, dialogue, lore
  - **Director-of-photography** — lights scenes, places cameras for cinematic moments
- All work gate-passed, git-committed, mesh-distributed
- Robert sleeps with showroom + 0 extra content. Wakes up to 5 new NPCs, 3 new buildings, 2 new vehicles. All gate-passed.

**Exit criterion:** Director console shows growth log of overnight changes. Robert can walk into the new content.

## Phase 6+ — Scale outward

- City block → multi-block → district → full city
- Multiplayer mesh-sync via #211 event bus (you in one truck, friend in another)
- Economy, missions, quests
- Photoreal LA → other locations
- Patent filings (Dec 2026, before Jan 4 2027 deadline)
- First public release on Steam (decision pending — Phase 6 scope review)

## How phases gate

A phase is complete when:
- All deliverables listed are checked off (PR merged to main)
- Exit criterion demonstrated end-to-end
- Director (Robert) explicitly says "Phase N complete, proceed"

Mid-phase pivots logged in DECISIONS.md, never silent.

---

This roadmap is the source of truth for phase priorities. Changes require an entry in DECISIONS.md.
