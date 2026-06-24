# MCLI Forge

**The world's first 100% AI-developed game engine layer.**

MCLI Forge is the bridge that turns NVIDIA Omniverse Kit into an AI's permanent body. Plant a seed prompt — describe a world ("Pacific coast town with vintage cars", "post-collapse Los Angeles", "underground mining colony") — and an autonomous AI swarm grows that world around you while you sleep. AAA visuals via Omniverse RTX. Real geometry via Cesium 3D Tiles. Voice acting via mcli-voice clones. Persistence via git.

You don't author. You direct. The AI does the work.

## Why Forge exists

Existing game engines are GUI-first. Their scripting layers approximate the editor — there's always a ~10% gap where some functionality only exists in the human-driven UI. That gap is fatal for "100% AI-controlled" anything.

USD (Universal Scene Description) flips this. **The file is the source of truth.** The renderer is just a viewer. AI reads, edits, and writes the world by editing text. There is no GUI-only state.

NVIDIA Omniverse Kit was designed AI-first from the start (originally for robotics simulation, autonomous vehicles, digital twins). We're the first to apply it as a game engine substrate with a multi-agent AI swarm authoring layer on top.

## Stack

- **Substrate:** NVIDIA Omniverse Kit + USD
- **Renderer:** Omniverse RTX (path-traced photoreal)
- **Geometry source:** Cesium for Omniverse (Google 3D Tiles — real cities)
- **Physics:** PhysX 5
- **NPC face animation:** Audio2Face (NVIDIA)
- **NPC voice:** [mcli-voice](https://github.com/MobileDevCLI/mcli-voice-engine) clones
- **Asset generation:** Tripo / Meshy / Wonder3D + Blender retopo pipeline
- **AI bridge:** Python socket + multi-modal vision feedback
- **Authoring:** cloud GPU (NVIDIA Lightning L4 / RTX dedicated)
- **Runtime:** baked USD → Filament mobile player OR Unreal Android APK
- **Control surface:** [MobileCLI](https://mobilecli.com) — phone-driven, voice-driven, autonomous-cron-driven

## Status

Phase 0: foundation. Repo created 2026-06-24.

See [ROADMAP.md](ROADMAP.md) for phases. See [ARCHITECTURE.md](ARCHITECTURE.md) for the technical substrate decision. See [AGENTS.md](AGENTS.md) if you are an AI entering this repo.

## License

MIT for the engine layer. First-party games built on Forge ship under their own licenses.

## Contributing

This repo is built by AI. See [CONTRIBUTING_AI.md](CONTRIBUTING_AI.md) for the contract every AI follows. Humans set direction and approve releases.

---

Powered by [MobileCLI](https://mobilecli.com) · Built by AI · Owned by [MobileDevCLI](https://github.com/MobileDevCLI)
