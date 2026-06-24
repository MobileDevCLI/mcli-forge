# MCLI Forge — Architecture

## The substrate decision

**MCLI Forge is built on NVIDIA Omniverse Kit + USD (Universal Scene Description).**

This is decision D-001 in DECISIONS.md. It is load-bearing for every other choice. Read the rationale there before proposing changes.

The short version: USD is text. Text is what AI authors. Other engines (Unreal, Unity, Godot, Bevy) have GUI-first editors with scripting layers that approximate them — there is always a ~10% functionality gap where AI cannot reach. USD eliminates the gap because the file IS the truth and the renderer is just a viewer.

## High-level system topology

```
┌──────────────────────────────────────────────────────────────────────┐
│ PHONE (MobileCLI) — your control panel                                │
│   • mcli-forge CLI commands (Termux)                                  │
│   • Voice control (mcli-voice → Whisper STT → action verbs)           │
│   • Director console (web UI in MobileCLI WebView)                    │
│   • Game runtime (packaged APK installed from cloud build)            │
└──────────────────────────────┬───────────────────────────────────────┘
                               │ SSH / HTTPS
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│ CLOUD SANDBOX (GPU-equipped: Lightning L4 / RTX dedicated / NVIDIA)   │
│                                                                       │
│ ┌────────────────────────────────────────────────────────────────┐  │
│ │ ORCHESTRATOR (Claude Code, long-running)                        │  │
│ │   • Reads world state, director directives, backlog             │  │
│ │   • Dispatches to specialist sub-agents                         │  │
│ │   • Mesh-aware (can fan out to phone fleet for parallel work)   │  │
│ └─────────────────────┬──────────────────────────────────────────┘  │
│                       │                                              │
│       ┌───────────────┼───────────────────────┐                      │
│       ▼               ▼                       ▼                      │
│ ┌──────────┐   ┌─────────────────┐   ┌─────────────────┐            │
│ │ ARCHITECT│   │ BUILDER (×N)    │   │ VERIFIER (×N)   │            │
│ │ • RFCs   │   │ • Implements    │   │ • Runs gates    │            │
│ │ • Schemas│   │   actions       │   │ • Reviews PRs   │            │
│ └──────────┘   └────────┬────────┘   └─────────────────┘            │
│                         │                                            │
│                         ▼                                            │
│ ┌────────────────────────────────────────────────────────────────┐  │
│ │ OMNIVERSE KIT (running on GPU)                                  │  │
│ │   • Kit runtime + RTX renderer                                  │  │
│ │   • USD scene graph = the world                                 │  │
│ │   • Cesium for Omniverse = real-world geometry (Google 3D Tiles)│  │
│ │   • Audio2Face = NPC lip-sync                                   │  │
│ │   • PhysX 5 = physics                                           │  │
│ │   • forge-bridge.py Kit extension = AI's nervous system         │  │
│ └────────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ ┌────────────────────────────────────────────────────────────────┐  │
│ │ ASSET PIPELINE (Builders dispatch to)                           │  │
│ │   • Tripo / Meshy / Wonder3D APIs → GLTF → USD import           │  │
│ │   • mcli-splat → Gaussian splat → USD point cloud import        │  │
│ │   • Blender retopo on Lightning L4 for hero assets              │  │
│ │   • mcli-voice → audio clip → Audio2Face mapping                │  │
│ └────────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ ┌────────────────────────────────────────────────────────────────┐  │
│ │ PERSISTENCE                                                     │  │
│ │   • Git repo: all USD files version-controlled                  │  │
│ │   • Every action commits to a branch, merged on gate pass       │  │
│ │   • Full world history → time-travel debugging                  │  │
│ └────────────────────────────────────────────────────────────────┘  │
│                                                                       │
│ ┌────────────────────────────────────────────────────────────────┐  │
│ │ APK PACKAGER                                                    │  │
│ │   • USD → mobile-optimized intermediate                         │  │
│ │   • Bake into APK (Unreal Android pipeline OR Filament player)  │  │
│ │   • Deliver to /sdcard/Download/ on phone                       │  │
│ └────────────────────────────────────────────────────────────────┘  │
└──────────────────────────────────────────────────────────────────────┘
```

## The Forge bridge — 6 layers

The bridge is what gives AI "100% control." Each layer is independent and runs as a separate process within the cloud sandbox.

### Layer 1 — Persistent Python bridge (`forge-bridge`)

An Omniverse Kit extension that opens a socket on port 8765 inside the Kit process. AI agents connect, send Python code or structured operations, get streaming responses. Multiplexed — multiple agents handled concurrently.

The bridge is the AI's nervous system. Every other layer composes on top of it.

Files: `forge/bridge/`
Entry: `forge_bridge.py` (Kit extension)
Protocol: JSON-line over TCP socket, async, bidirectional, streamable.

### Layer 2 — Vision feedback (`forge-eyes`)

Captures viewport from Kit at configurable frame rate (default 2 Hz). Sends to a buffer the orchestrator can pull on demand. When AI says "make the building taller," it queries `forge-eyes` for the current frame, multimodal-analyzes it, then issues the next action.

This is what no existing MCP server has — the perception closure. AI sees what it built.

Files: `forge/eyes/`

### Layer 3 — World state streaming (`forge-state`)

Continuously publishes USD scene delta to a SQLite store the orchestrator queries:
- Actor positions, components, materials, lighting (~1 Hz full sync)
- Player camera state (~10 Hz)
- Recent edit history (every action)

Files: `forge/state/`

### Layer 4 — Asset + import pipeline (`forge-asset`)

Unified interface to all asset generation services:
- Tripo AI (text-to-3D)
- Meshy (text-to-3D, image-to-3D)
- Wonder3D (text-to-3D with rigging)
- Quixel Megascans (photoreal PBR library)
- Cesium 3D Tiles (real-world geometry)
- mcli-splat (Gaussian splat capture)
- Blender retopo pass on Lightning L4 for hero assets

Output normalized to USD. Imported into world via action API.

Files: `forge/asset/`

### Layer 5 — Voice + face animation (`forge-voice`)

Bridges mcli-voice (your character clones: Norm, Clarkson, Mark Normand) to Audio2Face. Voice line generated → Audio2Face produces blend-shape animation → applied to NPC mesh in USD.

Files: `forge/voice/`

### Layer 6 — Director daemon (`forge-director`)

The long-running orchestrator. Event-driven, not cron-based:
- Subscribes to player position updates (game runtime → director)
- Subscribes to director directives (Robert → director via mcli)
- Maintains a priority queue of work
- Dispatches to Builder agents
- Reactive: player asked for X → produce X
- Proactive: player approaches unexplored region → generate it
- Ambient: when nothing else is happening, refine existing content

Files: `forge/director/`

## The bounded action API

When agents edit the LIVE WORLD (not the engine itself), every change is a declared action verb. Spec lives at `docs/actions/<verb>.md`.

Each verb spec includes:
- Parameters (typed, validated)
- Preconditions (what must be true before)
- Postconditions (what is true after)
- Quality gates that must pass
- Failure modes (declared error returns)
- Example invocation

Builders dispatch actions through the bridge. The bridge validates, runs preconditions, executes the action in Kit (typically by calling Python that manipulates USD), runs postcondition checks, returns result.

Initial action catalog (first batch in `docs/actions/`): 50 verbs covering scene/world, entity, NPC, vehicle, structure, player, audio, render, validation. See ROADMAP.md for the rollout order.

## Quality gates

Every change passes gates before merge. Five gate families:

1. **Asset gates** — poly count, texture resolution, manifold geometry, license metadata
2. **Action gates** — verb declared, parameters typed, preconditions met, postconditions verified
3. **Build gates** — Python lint, type-check, unit tests, no warnings
4. **Scene gates** — FPS budget on reference hardware, memory budget, no broken USD references
5. **Multi-AI coordination gates** — claim valid, no file conflict, Verifier approved, DECISIONS.md updated

Rules live in `docs/gates/*.yml`. The runner is `scripts/run_gates.py`. CI enforces on every PR.

## Persistence model

**Everything is in git.** USD files, asset registries, voice line manifests, action history.

- Every action that changes the world emits a commit on a branch
- Branch merges to `main` when gates pass and Verifier approves
- The world has a full history — you can time-travel any prior state
- Git LFS for binary assets above 50 MB

This is the patent claim under "AI-grown game world with git-traceable history."

## Mobile runtime

The game ships to your phone as one of:

**Option A — Unreal Android APK from USD**
- USD pipeline → Unreal import → Android packaging
- AAA visuals scaled to mobile by Unreal's mobile pipeline
- Proven path used by AAA studios

**Option B — Filament-based mobile player**
- USD → glTF intermediate → Filament loads on Android natively
- Smaller binary, no Unreal dependency
- We control the runtime entirely

We start with Option A for AAA-quality goal, retain Option B as fallback / alternative ship target.

## What this architecture does NOT do

- It does not run Omniverse Kit on a phone. The phone is the control surface and runtime, not the authoring host.
- It does not write engine code by AI prompt without RFC. New verbs and architectural changes go through `docs/decisions/`.
- It does not regenerate the world on player turn-around (we're not Genie 3). The world is permanent, persisted, baked.
- It does not require human authoring. Period. Humans direct, AI executes.

## Open architectural questions

These are in `docs/decisions/pending/`:
- D-002 Mobile runtime — Unreal pipeline vs Filament-direct
- D-003 Multi-agent locking — file-level vs USD-prim-level granularity
- D-004 Gaussian splat integration — backdrop only or also collision proxies
- D-005 Inworld AI vs custom NPC behavior layer

See `DECISIONS.md` index for status.

---

This document is the canonical architecture. Changes require an RFC in `docs/decisions/` and Director approval.
