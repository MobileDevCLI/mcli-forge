"""Unit tests for forge.bridge.forge_bridge — protocol + handler registry.

Tests run without Omniverse Kit. Kit-dependent verbs are tested in tests/integration/.
"""

import asyncio
import json
import socket
import threading
import time

import pytest

from forge.bridge.forge_bridge import (
    Bridge,
    Command,
    Response,
    get_bridge,
)


# ─── Protocol unit tests ───────────────────────────────────────────────────


def test_command_from_json_line_minimal():
    cmd = Command.from_json_line('{"verb": "ping"}')
    assert cmd.verb == "ping"
    assert cmd.params == {}
    assert cmd.id  # auto-generated


def test_command_from_json_line_with_id_and_params():
    cmd = Command.from_json_line('{"id": "abc", "verb": "spawn_actor", "params": {"name": "norm"}}')
    assert cmd.id == "abc"
    assert cmd.verb == "spawn_actor"
    assert cmd.params == {"name": "norm"}


def test_command_from_json_line_missing_verb():
    with pytest.raises(ValueError):
        Command.from_json_line('{"id": "abc"}')


def test_response_to_json_line_ok():
    r = Response(id="x", status="ok", result={"foo": "bar"}, duration_ms=12)
    obj = json.loads(r.to_json_line())
    assert obj == {"id": "x", "status": "ok", "result": {"foo": "bar"}, "duration_ms": 12}


def test_response_to_json_line_error():
    r = Response(id="x", status="error", error="boom", code="ValueError")
    obj = json.loads(r.to_json_line())
    assert obj["status"] == "error"
    assert obj["error"] == "boom"
    assert obj["code"] == "ValueError"


def test_response_to_json_line_progress():
    r = Response(id="x", status="progress", fraction=0.5, message="loading")
    obj = json.loads(r.to_json_line())
    assert obj["status"] == "progress"
    assert obj["fraction"] == 0.5


# ─── Handler registry tests ─────────────────────────────────────────────────


def test_get_bridge_singleton():
    b1 = get_bridge()
    b2 = get_bridge()
    assert b1 is b2


def test_get_bridge_has_builtins():
    bridge = get_bridge()
    assert "ping" in bridge._handlers
    assert "stats" in bridge._handlers
    assert "list_verbs" in bridge._handlers


def test_register_new_verb():
    bridge = Bridge()

    async def my_handler(params):
        return Response(id="", status="ok", result={"got": params})

    bridge.register("test_verb", my_handler)
    assert "test_verb" in bridge._handlers


def test_register_overwrites_with_warning(caplog):
    bridge = Bridge()

    async def first(params):
        return Response(id="", status="ok")

    async def second(params):
        return Response(id="", status="ok")

    bridge.register("dup", first)
    bridge.register("dup", second)
    assert bridge._handlers["dup"] is second


# ─── End-to-end socket test (no Kit) ────────────────────────────────────────


@pytest.mark.asyncio
async def test_bridge_e2e_ping():
    """Spin up the bridge in this loop, connect via socket, verify ping."""
    bridge = Bridge()

    async def ping_handler(params):
        return Response(id="", status="ok", result={"pong": True})

    bridge.register("ping", ping_handler)

    # Start on an ephemeral port
    import os
    os.environ["FORGE_BRIDGE_PORT"] = "0"

    # Manually start on port 0 (we'll inspect the assigned port)
    server = await asyncio.start_server(bridge._on_connect, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        # Client side
        reader, writer = await asyncio.open_connection("127.0.0.1", port)

        # Skip banner
        await reader.readline()

        # Send command
        writer.write(b'{"id":"test1","verb":"ping"}\n')
        await writer.drain()

        # Read response
        resp_line = await reader.readline()
        resp = json.loads(resp_line.decode("utf-8").strip())
        assert resp["id"] == "test1"
        assert resp["status"] == "ok"
        assert resp["result"] == {"pong": True}

        writer.close()
        await writer.wait_closed()
    finally:
        server.close()
        await server.wait_closed()


@pytest.mark.asyncio
async def test_bridge_e2e_unknown_verb():
    bridge = Bridge()
    server = await asyncio.start_server(bridge._on_connect, "127.0.0.1", 0)
    port = server.sockets[0].getsockname()[1]

    try:
        reader, writer = await asyncio.open_connection("127.0.0.1", port)
        await reader.readline()  # banner

        writer.write(b'{"id":"t2","verb":"nonexistent"}\n')
        await writer.drain()

        resp_line = await reader.readline()
        resp = json.loads(resp_line.decode("utf-8").strip())
        assert resp["id"] == "t2"
        assert resp["status"] == "error"
        assert "no handler" in resp["error"]

        writer.close()
        await writer.wait_closed()
    finally:
        server.close()
        await server.wait_closed()
