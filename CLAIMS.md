# CLAIMS.md — active work claims

This file is managed by `scripts/claim.py`. Do not edit by hand. Concurrency-critical.

## Active claims

(none — repo just initialized)

## Recently released

(none)

## Format

```
- task_id: <id from backlog/queue.jsonl or ad-hoc>
  agent: <agent-id>
  role: <Director|Architect|Builder|Verifier|Asset|Voice|Tester|DocWriter>
  started: <ISO-8601 UTC>
  expected_duration_min: <int>
  worktree: <absolute path>
  branch: <git branch name>
  files: [<list of files the agent intends to edit>]
  status: in_progress | paused | abandoned | completed
```

Released claims move to `Recently released` for 24h then are archived.
