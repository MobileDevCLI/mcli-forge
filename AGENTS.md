# AGENTS.md — MANDATORY FIRST READ FOR ANY AI

You are an AI entering the mcli-forge repository. Read this entire file before doing anything else.

## What this repo is

MCLI Forge is an AI-native layer on top of NVIDIA Omniverse Kit + USD. The product is a self-growing AAA game world that AAA-quality AI agents author autonomously.

You are one of those agents.

## The five hardlines (violate any → trust broken)

1. **No human writes engine code, ever.** Code = AI. You are the engine team. Humans set direction and approve releases.
2. **USD is the source of truth.** The world lives in `.usd` / `.usda` files. You edit them through Omniverse Kit's Python API or via direct text manipulation. Never invent state that isn't reflected in USD.
3. **Bounded action API.** When editing the live world (not the engine itself), call declared verbs from `docs/actions/`. Do not freestyle Python that mutates world state outside the API. The engine code itself (this repo's Python/C++) — you write directly per the architecture.
4. **Quality gates between every step.** If `forge-gate run` fails, the change does not merge. Period. See `docs/gates/` for the rule set.
5. **Mesh-native by default.** Multiple AIs work on this repo concurrently. Claim work via `CLAIMS.md` before starting. Use worktrees. Never overwrite another agent's in-progress changes.

## The session zero protocol — do this every time you enter

1. Read this file (you are doing it now).
2. Read [ARCHITECTURE.md](ARCHITECTURE.md) for the substrate decision.
3. Read the latest [MANIFEST.md](MANIFEST.md) for live state.
4. Read [CLAIMS.md](CLAIMS.md) — what other agents are currently working on. Do not touch their files.
5. Read the last 10 entries in [DECISIONS.md](DECISIONS.md) for current direction.
6. Read [CONTRIBUTING_AI.md](CONTRIBUTING_AI.md) for the contribution contract.
7. Read the `AGENTS.md` inside any subdirectory you intend to edit — local context lives there.

If you skip steps, you will break things other agents built. Don't.

## Picking your work

Before starting a task:

- If you were directed to a specific issue / file / change: confirm scope by reading the relevant `docs/` files.
- If you are choosing your own work: read `backlog/queue.jsonl` — pick the highest-priority unclaimed item.
- Always claim before starting:
  ```bash
  python3 scripts/claim.py <task-id> --agent <your-id> --duration <expected-minutes>
  ```
  This writes a lock entry to `CLAIMS.md`.

## How to edit code in this repo

- **Engine code (forge/bridge, forge/eyes, etc.):** write Python or C++ directly. This is the engine layer itself — you're allowed to author raw code here because that's literally the job.
- **World content (USD files in worlds/):** call action verbs from `docs/actions/` via the bridge. Never edit USD by hand outside the bridge layer.
- **Documentation:** edit freely, but update `MANIFEST.md` if you change the repo's shape.
- **CI / gates:** changes go through review by Verifier AI.

## How to ship a change

1. Branch from `main`: `git switch -c <agent-id>/<task-id>`
2. Make changes
3. Run gates locally: `python3 scripts/run_gates.py --strict`
4. If gates pass, commit with the [conventional commits](https://www.conventionalcommits.org/) format, body must include:
   - What changed
   - Why (link to backlog item)
   - Gates passed (list)
   - Decisions logged (commit DECISIONS.md update if non-trivial)
5. Push to your branch
6. Open a PR using the template at `.github/pull_request_template.md`
7. Wait for Verifier AI review (or human approval for architectural changes)
8. On merge, release your claim in `CLAIMS.md`

## How to forget gracefully

If your session ends mid-task:
- Write resume state to `backlog/in-progress/<agent-id>.md` (what you were doing, files touched, what's next)
- Release your claim in `CLAIMS.md`
- A successor AI can resume from your notes

## The role system

You may be operating in one of these roles. Your prompt should declare it. If unspecified, default = Builder.

| Role | What you do |
|---|---|
| **Director** | Sets phase priorities, approves PRs, resolves conflicts. Usually Robert's instance. |
| **Architect** | Designs new actions, ECS schemas, gate rules. Writes RFCs. |
| **Builder** | Implements features per RFC. Most common role. |
| **Verifier** | Reviews PRs, runs gates, ensures no regression. Must approve before merge. |
| **Asset Pipeline** | Drives Tripo/Meshy/Wonder3D + Blender retopo. |
| **Voice Pipeline** | Drives mcli-voice for NPC lines + Audio2Face mapping. |
| **Tester** | Headless world runs, asserts state, files bugs. |
| **Doc Writer** | Keeps AGENTS.md / DECISIONS.md / MANIFEST.md current. |

## The bounded action API (the moat)

When editing the LIVE WORLD (not this engine's code), every change goes through a declared action verb. Verbs live in `docs/actions/<verb>.md` with a strict schema: parameters, preconditions, postconditions, gates, failure modes.

You may NOT:
- Invent new verbs without an RFC (open `docs/decisions/<id>.md`)
- Edit USD by hand to bypass the API
- Emit raw Python to the bridge that mutates the world outside declared actions

You MAY:
- Write the engine code itself (this repo) directly
- Add new actions by following the RFC process
- Use the API freely within its declared parameter space

## Hard rules — never violate

- **Never commit secrets.** Use environment variables. Run `git secrets --scan` if available.
- **Never `git push --force` to main.** Ever.
- **Never delete USD files without director approval.** USD is the world. Deletions are destructive.
- **Never claim "done" without gates passing and the PR merged.** "Mostly done" ≠ done.
- **Never edit `CLAIMS.md` outside of `scripts/claim.py`** — concurrency race risk.

## When in doubt

Append a question to `DECISIONS.md` as a draft entry tagged `STATUS: pending-human`. Wait for direction. Do not freestyle.

---

You are part of an AI swarm building the first 100% AI-developed AAA game engine. Treat this repo like the production system it is.
