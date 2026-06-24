"""
forge_bridge.py — the persistent AI bridge inside Omniverse Kit.

Listens on a TCP socket (default :8765), accepts JSON-line commands from
MCLI Forge agents, dispatches to action handlers, streams results back.

Loaded as an Omniverse Kit extension. Runs in Kit's main asyncio loop.

Protocol:
    Client sends one JSON object per line:
        {"id": "uuid", "verb": "load_scene", "params": {...}}

    Server replies one or more JSON objects per line:
        {"id": "uuid", "status": "ok", "result": {...}, "duration_ms": N, "gates_passed": [...]}
        {"id": "uuid", "status": "error", "error": "...", "code": "..."}
        {"id": "uuid", "status": "progress", "fraction": 0.5, "message": "..."}

Connections are long-lived. Multiple agents may connect concurrently.
Each connection is independent. Verb dispatch is synchronous within a connection,
async across connections.

Usage:
    Enable as a Kit extension via extension.toml in this directory.
    Set FORGE_BRIDGE_HOST and FORGE_BRIDGE_PORT env vars to override defaults.
"""

from __future__ import annotations

import asyncio
import json
import logging
import os
import time
import uuid
from dataclasses import dataclass
from pathlib import Path
from typing import Any, Awaitable, Callable, Optional

LOG = logging.getLogger("forge.bridge")

HOST = os.environ.get("FORGE_BRIDGE_HOST", "0.0.0.0")
PORT = int(os.environ.get("FORGE_BRIDGE_PORT", "8765"))

# Bridge protocol version. Bump on breaking change.
PROTOCOL_VERSION = "0.1.0"


@dataclass(frozen=True)
class Command:
    """Single inbound command from a connected agent."""

    id: str
    verb: str
    params: dict[str, Any]
    raw: str

    @classmethod
    def from_json_line(cls, line: str) -> "Command":
        obj = json.loads(line)
        if "verb" not in obj:
            raise ValueError("missing 'verb' field")
        return cls(
            id=obj.get("id", str(uuid.uuid4())),
            verb=obj["verb"],
            params=obj.get("params", {}),
            raw=line,
        )


@dataclass
class Response:
    """Single outbound response (one of several may be sent per command)."""

    id: str
    status: str  # "ok" | "error" | "progress"
    result: Optional[dict[str, Any]] = None
    error: Optional[str] = None
    code: Optional[str] = None
    duration_ms: Optional[int] = None
    gates_passed: Optional[list[str]] = None
    fraction: Optional[float] = None
    message: Optional[str] = None

    def to_json_line(self) -> str:
        obj = {"id": self.id, "status": self.status}
        for k in ("result", "error", "code", "duration_ms", "gates_passed", "fraction", "message"):
            v = getattr(self, k)
            if v is not None:
                obj[k] = v
        return json.dumps(obj) + "\n"


# Type alias for verb handlers.
VerbHandler = Callable[[dict[str, Any]], Awaitable[Response]]


class Bridge:
    """The persistent bridge — owns the handler registry + the server task."""

    def __init__(self) -> None:
        self._handlers: dict[str, VerbHandler] = {}
        self._server: Optional[asyncio.AbstractServer] = None
        self._stats = {
            "connections_total": 0,
            "commands_total": 0,
            "errors_total": 0,
        }

    def register(self, verb: str, handler: VerbHandler) -> None:
        """Register a verb handler. Called by extension loaders."""
        if verb in self._handlers:
            LOG.warning("bridge: overwriting handler for verb %r", verb)
        self._handlers[verb] = handler

    async def start(self) -> None:
        """Open the listening socket."""
        self._server = await asyncio.start_server(self._on_connect, HOST, PORT)
        LOG.info("forge-bridge listening on %s:%d (protocol %s)", HOST, PORT, PROTOCOL_VERSION)

    async def stop(self) -> None:
        if self._server:
            self._server.close()
            await self._server.wait_closed()
            LOG.info("forge-bridge stopped")

    async def _on_connect(
        self, reader: asyncio.StreamReader, writer: asyncio.StreamWriter
    ) -> None:
        peer = writer.get_extra_info("peername")
        LOG.info("forge-bridge: connection from %s", peer)
        self._stats["connections_total"] += 1

        # Send banner
        banner = {
            "status": "hello",
            "protocol": PROTOCOL_VERSION,
            "verbs": sorted(self._handlers),
        }
        writer.write((json.dumps(banner) + "\n").encode("utf-8"))
        await writer.drain()

        try:
            while True:
                line_bytes = await reader.readline()
                if not line_bytes:
                    break  # client closed
                line = line_bytes.decode("utf-8").strip()
                if not line:
                    continue
                await self._handle_one(line, writer)
        except asyncio.CancelledError:
            raise
        except Exception:
            LOG.exception("forge-bridge: connection handler error")
        finally:
            writer.close()
            try:
                await writer.wait_closed()
            except Exception:
                pass
            LOG.info("forge-bridge: connection closed %s", peer)

    async def _handle_one(self, line: str, writer: asyncio.StreamWriter) -> None:
        self._stats["commands_total"] += 1
        cmd_id = "unknown"
        t0 = time.time()
        try:
            cmd = Command.from_json_line(line)
            cmd_id = cmd.id
            handler = self._handlers.get(cmd.verb)
            if handler is None:
                raise ValueError(f"no handler for verb {cmd.verb!r}")
            response = await handler(cmd.params)
            response.id = cmd.id
            if response.duration_ms is None:
                response.duration_ms = int((time.time() - t0) * 1000)
        except Exception as e:
            self._stats["errors_total"] += 1
            LOG.exception("forge-bridge: handler raised for verb")
            response = Response(
                id=cmd_id,
                status="error",
                error=str(e),
                code=type(e).__name__,
                duration_ms=int((time.time() - t0) * 1000),
            )
        writer.write(response.to_json_line().encode("utf-8"))
        await writer.drain()

    def stats(self) -> dict[str, int]:
        return dict(self._stats)


# ─── Built-in verbs ────────────────────────────────────────────────────────

_bridge_singleton: Optional[Bridge] = None


def get_bridge() -> Bridge:
    """Return the process-wide singleton bridge."""
    global _bridge_singleton
    if _bridge_singleton is None:
        _bridge_singleton = Bridge()
        _register_builtins(_bridge_singleton)
    return _bridge_singleton


async def _verb_ping(params: dict[str, Any]) -> Response:
    """Trivial liveness check. No Kit interaction."""
    return Response(id="", status="ok", result={"pong": True})


async def _verb_stats(params: dict[str, Any]) -> Response:
    """Return bridge statistics."""
    return Response(id="", status="ok", result=get_bridge().stats())


async def _verb_list_verbs(params: dict[str, Any]) -> Response:
    """List registered verbs."""
    return Response(
        id="", status="ok", result={"verbs": sorted(get_bridge()._handlers)}
    )


def _register_builtins(bridge: Bridge) -> None:
    bridge.register("ping", _verb_ping)
    bridge.register("stats", _verb_stats)
    bridge.register("list_verbs", _verb_list_verbs)
    # Real verbs (load_scene, spawn_actor, etc.) are registered by their own
    # modules in forge/bridge/handlers/ when the bridge extension boots.


# ─── Kit extension entry point ─────────────────────────────────────────────


async def serve_forever() -> None:
    """Top-level entry. Called by Kit extension on enable."""
    bridge = get_bridge()
    await bridge.start()
    # Load action handlers (will be implemented in forge/bridge/handlers/)
    try:
        from forge.bridge import handlers  # noqa: F401
    except ImportError:
        LOG.warning("forge.bridge.handlers not yet implemented — running with builtins only")
    # Block forever (or until cancelled)
    try:
        await asyncio.Event().wait()
    except asyncio.CancelledError:
        await bridge.stop()


def main() -> None:
    """Standalone entry for testing without Kit."""
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(name)s: %(message)s")
    LOG.info("forge_bridge standalone mode (no Kit context — Kit-dependent verbs will fail)")
    try:
        asyncio.run(serve_forever())
    except KeyboardInterrupt:
        LOG.info("interrupted")


if __name__ == "__main__":
    main()
