"""forge.bridge.handlers — verb implementations.

Each module in this package implements one declared action verb. On import,
each module registers itself with the bridge by calling
`get_bridge().register(verb, handler)`.

The bridge's `serve_forever()` does `from forge.bridge import handlers` at
startup, which triggers all registrations.

Handlers may be Unreal-specific (importing `unreal.*`) or host-agnostic.
Unreal handlers raise ImportError gracefully if `unreal` isn't available,
so the bridge can still serve `ping`/`stats`/`list_verbs` in environments
without the engine (e.g. running tests from a phone).
"""

from __future__ import annotations

import logging

LOG = logging.getLogger("forge.bridge.handlers")

# Import each handler module. Failures are logged but don't kill the bridge.
_HANDLERS = [
    "load_scene",
    # More handlers added per Phase 0 backlog (F-004..F-010)
]

for name in _HANDLERS:
    try:
        module = __import__(f"forge.bridge.handlers.{name}", fromlist=["register"])
        if hasattr(module, "register"):
            module.register()
            LOG.info("registered handler: %s", name)
        else:
            LOG.warning("handler %s has no register() function", name)
    except ImportError as e:
        LOG.warning("handler %s failed to import (likely Unreal not available): %s", name, e)
    except Exception:
        LOG.exception("handler %s failed to register", name)
