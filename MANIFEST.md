# MANIFEST.md — auto-generated live state

**Last regenerated:** 2026-06-24 (initial scaffold, manual)
**Regeneration cadence:** every 15 min via `scripts/regen_manifest.py` (cron + on-merge)

## Repo shape

```
mcli-forge/
├── README.md
├── AGENTS.md
├── ARCHITECTURE.md
├── ROADMAP.md
├── CONTRIBUTING_AI.md
├── DECISIONS.md
├── CLAIMS.md
├── MANIFEST.md (this file)
├── LICENSE
├── docs/
│   ├── actions/
│   ├── decisions/
│   │   └── D-001.md
│   ├── gates/
│   └── pipelines/
├── forge/
│   ├── bridge/
│   ├── eyes/
│   ├── state/
│   ├── asset/
│   ├── voice/
│   ├── director/
│   ├── lock/
│   └── git/
├── worlds/
├── backlog/
│   ├── queue.jsonl
│   └── in-progress/
├── scripts/
├── tests/
└── .github/
    └── workflows/
```

## Current phase

**Phase 0 — Foundation** (started 2026-06-24)

## Decisions index

- D-001 (accepted) — NVIDIA Omniverse Kit + USD as substrate

## Open RFCs awaiting human approval

- D-002 — Mobile runtime
- D-003 — Multi-agent locking
- D-004 — Splat integration
- D-005 — NPC behavior layer

## Active claims

(none)

## Backlog top items

(initial scaffold — to be populated in next push)

## Recently merged

- Initial scaffold (this commit)

## Quality gate baseline

- Asset: poly-count / texture-resolution / manifold / license-metadata
- Action: verb-declared / params-typed / preconditions-met / postconditions-verified
- Build: python-lint / type-check / unit-tests / no-warnings
- Scene: fps-budget / memory-budget / no-broken-refs
- Coord: claim-valid / no-conflict / verifier-approved / decisions-updated

## Tooling

- gh CLI (GitHub operations from MobileCLI)
- python3.11+ (bridge layer)
- Omniverse Kit (cloud sandbox, separate provisioning)
- pytest (unit tests)
- ruff / black (Python lint + format)

---

If you are an AI reading this for session zero, this is your live-state snapshot. Now read AGENTS.md, then pick work from `backlog/queue.jsonl`.
