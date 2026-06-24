# AGENTS.md — `forge/bridge/`

## What lives here

The persistent Python bridge that runs inside Omniverse Kit. It opens a TCP socket, accepts JSON-line commands from connected AI agents, dispatches to verb handlers, streams responses back.

Entry: `forge_bridge.py`
Extension manifest: `extension.toml` (Kit loads this directory as an extension)
Per-verb handlers: `handlers/<verb>.py`

## When editing this directory

1. **Bridge protocol is wire-stable.** Any change to the JSON protocol bumps `PROTOCOL_VERSION` and opens an RFC (D-XXX).
2. **Handlers must be async.** Kit runs in asyncio.
3. **Never block the Kit main loop.** Long-running work goes to a thread executor or background task.
4. **Every handler must report progress for operations > 500 ms.** Stream `Response(status="progress", ...)` updates.
5. **Errors are structured.** Always set both `error` (human readable) and `code` (machine readable).

## How a new verb gets added

1. RFC accepted (D-XXX)
2. Spec written at `docs/actions/<verb>.md`
3. Handler implemented at `forge/bridge/handlers/<verb>.py`:
   ```python
   from forge.bridge.forge_bridge import Response, get_bridge

   async def handle(params: dict) -> Response:
       # validate params
       # check preconditions
       # do work (via omni.usd / omni.kit / etc.)
       # check postconditions
       # return Response
       ...

   def register():
       get_bridge().register("<verb>", handle)
   ```
4. `handlers/__init__.py` imports the new module
5. Unit test at `tests/actions/test_<verb>.py`
6. PR with all four files

## Why we hand-rolled the protocol instead of MCP

MCP servers expose curated verbs as the boundary. We need the *opposite*: a substrate where AI can write any Python and have it executed in Kit. Our protocol carries `verb` for declared safe operations AND `eval` (planned) for unrestricted Python in Director-approved contexts. MCP's design constrains rather than enables that.

See D-001 for full rationale.

## Common Kit imports for handlers

```python
import omni.usd
from pxr import Usd, UsdGeom, Sdf, Gf
import omni.kit.commands
```

USD prim manipulation flows through `pxr` (Pixar's Python SDK). Kit operations (loading stages, taking snapshots) flow through `omni.*`.
