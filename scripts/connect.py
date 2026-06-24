#!/usr/bin/env python3
"""
connect.py — CLI client that talks to a running forge-bridge from MobileCLI.

Used from any Termux shell on Robert's phone to dispatch action verbs into
the cloud-hosted Omniverse Kit instance.

Examples:
    # ping bridge
    python3 scripts/connect.py --host <cloud-ip> ping

    # send a structured verb
    python3 scripts/connect.py --host <cloud-ip> dispatch '{"verb": "load_scene", "params": {"path": "worlds/test.usda"}}'

    # stream stats
    python3 scripts/connect.py --host <cloud-ip> stats

This script is intentionally pure stdlib — runs anywhere Python 3.9+ is
available, including Termux on ARM64 Android.
"""

from __future__ import annotations

import argparse
import json
import socket
import sys
import uuid


def send_and_receive(host: str, port: int, payload: dict, timeout: float = 30.0) -> list[dict]:
    """Open a connection, send one command, read responses until newline-terminated 'ok' or 'error'."""
    with socket.create_connection((host, port), timeout=timeout) as sock:
        sock_file = sock.makefile("rwb", buffering=0)

        # Read banner
        banner_line = sock_file.readline().decode("utf-8").strip()
        try:
            banner = json.loads(banner_line)
            print(f"# connected: protocol={banner.get('protocol')} verbs={banner.get('verbs')}", file=sys.stderr)
        except json.JSONDecodeError:
            print(f"# banner parse failed: {banner_line!r}", file=sys.stderr)

        # Send payload
        if "id" not in payload:
            payload["id"] = str(uuid.uuid4())
        sock_file.write((json.dumps(payload) + "\n").encode("utf-8"))
        sock_file.flush()

        # Collect responses until we see status in {ok, error}
        responses: list[dict] = []
        while True:
            line = sock_file.readline()
            if not line:
                break
            try:
                resp = json.loads(line.decode("utf-8").strip())
            except json.JSONDecodeError:
                continue
            responses.append(resp)
            if resp.get("status") in {"ok", "error"}:
                break
        return responses


def cmd_ping(args: argparse.Namespace) -> int:
    responses = send_and_receive(args.host, args.port, {"verb": "ping"})
    print(json.dumps(responses, indent=2))
    return 0 if responses and responses[-1].get("status") == "ok" else 1


def cmd_stats(args: argparse.Namespace) -> int:
    responses = send_and_receive(args.host, args.port, {"verb": "stats"})
    print(json.dumps(responses, indent=2))
    return 0 if responses and responses[-1].get("status") == "ok" else 1


def cmd_list_verbs(args: argparse.Namespace) -> int:
    responses = send_and_receive(args.host, args.port, {"verb": "list_verbs"})
    print(json.dumps(responses, indent=2))
    return 0 if responses and responses[-1].get("status") == "ok" else 1


def cmd_dispatch(args: argparse.Namespace) -> int:
    try:
        payload = json.loads(args.json_payload)
    except json.JSONDecodeError as e:
        print(f"invalid JSON payload: {e}", file=sys.stderr)
        return 2
    if "verb" not in payload:
        print("payload missing 'verb' field", file=sys.stderr)
        return 2
    responses = send_and_receive(args.host, args.port, payload, timeout=args.timeout)
    print(json.dumps(responses, indent=2))
    return 0 if responses and responses[-1].get("status") == "ok" else 1


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(description="Talk to a running forge-bridge.")
    p.add_argument("--host", default="127.0.0.1", help="bridge host (default 127.0.0.1)")
    p.add_argument("--port", type=int, default=8765, help="bridge port (default 8765)")
    p.add_argument("--timeout", type=float, default=30.0, help="per-command timeout in seconds")
    sub = p.add_subparsers(dest="cmd", required=True)

    sub.add_parser("ping", help="liveness check")
    sub.add_parser("stats", help="bridge statistics")
    sub.add_parser("list-verbs", help="list registered verbs")

    dispatch = sub.add_parser("dispatch", help="send a raw verb")
    dispatch.add_argument("json_payload", help='JSON payload, e.g. \'{"verb":"load_scene","params":{"path":"..."}}\'')

    return p


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    handlers = {
        "ping": cmd_ping,
        "stats": cmd_stats,
        "list-verbs": cmd_list_verbs,
        "dispatch": cmd_dispatch,
    }
    return handlers[args.cmd](args)


if __name__ == "__main__":
    sys.exit(main())
