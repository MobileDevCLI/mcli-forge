#!/bin/bash
# provision-ue5.sh — install UE5 + plugins + Forge bridge on a Linux GPU host.
#
# Run on the cloud host (Lightning Studio / Vast / RunPod / RTX desktop):
#   bash scripts/provision-ue5.sh
#
# Idempotent — safe to re-run.
# Reads ~/.config/forge/epic.json for Epic credentials (or prompts on first run).
#
# Requires: Ubuntu 22.04+, NVIDIA RTX GPU (Turing+), ≥200GB free disk, ≥16GB VRAM.

set -euo pipefail

FORGE_HOME="${FORGE_HOME:-$HOME/mcli-forge}"
UE_VERSION="${UE_VERSION:-5.8.0}"
UE_INSTALL_DIR="${UE_INSTALL_DIR:-$HOME/UnrealEngine}"
EPIC_CONFIG="${EPIC_CONFIG:-$HOME/.config/forge/epic.json}"
LOG_DIR="${LOG_DIR:-$HOME/forge-logs}"

mkdir -p "$LOG_DIR" "$(dirname "$EPIC_CONFIG")"

log() { echo "[$(date -Iseconds)] $*" | tee -a "$LOG_DIR/provision.log"; }

log "=== Forge UE5 provisioning starting ==="
log "FORGE_HOME=$FORGE_HOME"
log "UE_VERSION=$UE_VERSION"
log "UE_INSTALL_DIR=$UE_INSTALL_DIR"

# ─── Step 0: sanity check the host ─────────────────────────────────────────

log "Step 0: host sanity check"
if ! command -v nvidia-smi >/dev/null; then
    log "FATAL: nvidia-smi not found — no NVIDIA driver. Aborting."
    exit 1
fi
nvidia-smi --query-gpu=name,memory.total,compute_cap --format=csv | tee -a "$LOG_DIR/provision.log"

# Check VRAM ≥16GB
VRAM_GB=$(nvidia-smi --query-gpu=memory.total --format=csv,noheader,nounits | head -1 | awk '{print int($1/1024)}')
if [ "$VRAM_GB" -lt 16 ]; then
    log "FATAL: GPU has only ${VRAM_GB}GB VRAM, need ≥16GB for UE5. Aborting."
    exit 1
fi

# Check compute capability ≥7.5 (Turing minimum for UE5 Lumen/Nanite)
COMPUTE_CAP=$(nvidia-smi --query-gpu=compute_cap --format=csv,noheader | head -1)
COMPUTE_CAP_INT=$(echo "$COMPUTE_CAP" | awk -F. '{print $1*10+$2}')
if [ "$COMPUTE_CAP_INT" -lt 75 ]; then
    log "FATAL: GPU compute capability $COMPUTE_CAP < 7.5. UE5 Lumen/Nanite requires Turing or newer."
    exit 1
fi

# Check disk
FREE_GB=$(df -BG "$HOME" | awk 'NR==2 {print int($4)}')
if [ "$FREE_GB" -lt 200 ]; then
    log "WARNING: only ${FREE_GB}GB free in \$HOME. UE5 needs ~50GB + Cesium cache. Proceeding but watch space."
fi

# ─── Step 1: system packages ───────────────────────────────────────────────

log "Step 1: installing system packages"
sudo apt-get update
sudo apt-get install -y \
    build-essential \
    cmake \
    libssl-dev \
    libcurl4-openssl-dev \
    libx11-dev \
    libxcursor-dev \
    libxinerama-dev \
    libxrandr-dev \
    libxi-dev \
    libgl1-mesa-dev \
    libvulkan1 \
    vulkan-tools \
    libsdl2-dev \
    python3.11 \
    python3.11-venv \
    python3-pip \
    git \
    curl \
    wget \
    unzip \
    htop \
    tmux \
    openssh-server

# ─── Step 2: clone or update repo ──────────────────────────────────────────

log "Step 2: cloning mcli-forge repo"
if [ ! -d "$FORGE_HOME/.git" ]; then
    git clone https://github.com/MobileDevCLI/mcli-forge "$FORGE_HOME"
else
    (cd "$FORGE_HOME" && git pull --ff-only)
fi

# ─── Step 3: Epic Games credentials ────────────────────────────────────────

if [ ! -f "$EPIC_CONFIG" ]; then
    log "Step 3: Epic Games credentials needed"
    log "Open https://www.unrealengine.com/account/connections in a browser."
    log "Connect your GitHub account to Epic. This authorizes the UE5 source download."
    log "Then re-run this script. Or paste your Epic Games auth token (offline_access scope):"
    read -r EPIC_TOKEN
    cat > "$EPIC_CONFIG" <<JSON
{"epic_oauth_token": "$EPIC_TOKEN"}
JSON
    chmod 600 "$EPIC_CONFIG"
fi

# ─── Step 4: install UE5 ───────────────────────────────────────────────────

if [ ! -d "$UE_INSTALL_DIR/Engine/Binaries/Linux" ]; then
    log "Step 4: installing Unreal Engine $UE_VERSION"
    log "  This is a ~50GB download — expect 10-30 min depending on bandwidth"
    # NB: Epic distributes UE5 Linux as binaries (no need to build from source).
    # Download URL pattern:
    #   https://www.unrealengine.com/linux  (auth-walled)
    # Once authorized via Epic OAuth (Step 3), fetch the latest 5.8.x release.
    # Save to $UE_INSTALL_DIR.
    #
    # For now we surface the manual fallback if the OAuth-authed download
    # endpoint is not reachable from this host:
    log "  IF the automated Epic download fails, manually:"
    log "    1. On a browser: https://www.unrealengine.com/linux"
    log "    2. Download UE 5.8 Linux .tar.gz to this host"
    log "    3. tar -xzf UnrealEngine-5.8.0-linux.tar.gz -C \$HOME/"
    log "    4. Re-run this script — it will detect the install and skip"

    # Attempt the automated path here (placeholder — Epic OAuth flow is fragile,
    # may require interactive consent on first run; safer to start manual then automate):
    log "  Attempting OAuth-authed download..."
    log "  (NOT YET IMPLEMENTED — current script requires manual UE5 download per fallback above)"
    log "  Re-run this script after manual UE5 extraction completes."
    exit 2
else
    log "Step 4: Unreal Engine already installed at $UE_INSTALL_DIR — skipping"
fi

# ─── Step 5: install Cesium for Unreal plugin ──────────────────────────────

CESIUM_PLUGIN_DIR="$UE_INSTALL_DIR/Engine/Plugins/Marketplace/CesiumForUnreal"
if [ ! -d "$CESIUM_PLUGIN_DIR" ]; then
    log "Step 5: installing Cesium for Unreal plugin"
    mkdir -p "$(dirname "$CESIUM_PLUGIN_DIR")"
    # Cesium for Unreal is distributed via Epic Marketplace OR GitHub
    # GitHub mirror: CesiumGS/cesium-unreal — public, MIT-equivalent
    git clone --depth 1 --branch v2.x https://github.com/CesiumGS/cesium-unreal.git "$CESIUM_PLUGIN_DIR"
    # Build the plugin against the installed UE
    cd "$CESIUM_PLUGIN_DIR"
    "$UE_INSTALL_DIR/Engine/Build/BatchFiles/RunUAT.sh" BuildPlugin \
        -plugin="$CESIUM_PLUGIN_DIR/CesiumForUnreal.uplugin" \
        -package="$CESIUM_PLUGIN_DIR/Build" \
        -targetplatforms=Linux
    cd "$FORGE_HOME"
else
    log "Step 5: Cesium plugin already installed — skipping"
fi

# ─── Step 6: Python venv for Forge bridge ──────────────────────────────────

log "Step 6: setting up Python venv for Forge"
if [ ! -d "$FORGE_HOME/.venv" ]; then
    python3.11 -m venv "$FORGE_HOME/.venv"
fi
"$FORGE_HOME/.venv/bin/pip" install --upgrade pip
"$FORGE_HOME/.venv/bin/pip" install -e "$FORGE_HOME[dev]"

# ─── Step 7: Forge bridge as UE5 Python extension ──────────────────────────

log "Step 7: wiring Forge bridge into UE5"
# UE5 Python extensions live in:
#   <Project>/Content/Python/init_unreal.py
# OR engine-wide at:
#   $UE_INSTALL_DIR/Engine/Plugins/Experimental/PythonScriptPlugin/...
#
# We create a small launcher that imports forge.bridge and starts serve_forever()
# inside the UE editor's Python interpreter.
FORGE_UE_INIT="$UE_INSTALL_DIR/Engine/Content/Python/init_unreal.py"
mkdir -p "$(dirname "$FORGE_UE_INIT")"
cat > "$FORGE_UE_INIT" <<PYEOF
# Forge bridge UE5 entry — runs inside the editor's Python interpreter.
# Loaded automatically when UE5 starts with Python scripting enabled.
import sys
import asyncio
import threading

sys.path.insert(0, "$FORGE_HOME")

def _start_bridge():
    from forge.bridge import serve_forever
    loop = asyncio.new_event_loop()
    asyncio.set_event_loop(loop)
    try:
        loop.run_until_complete(serve_forever())
    except Exception as e:
        print(f"[Forge] bridge crashed: {e}", file=sys.stderr)

# Start in a background thread so we don't block the editor
threading.Thread(target=_start_bridge, name="forge-bridge", daemon=True).start()
print("[Forge] bridge starting on :8765 (background thread)")
PYEOF

# ─── Step 8: smoke test ────────────────────────────────────────────────────

log "Step 8: launching UE5 in background for smoke test"
# Launch UE5 headless with our Python extension loaded
nohup "$UE_INSTALL_DIR/Engine/Binaries/Linux/UnrealEditor-Cmd" \
    -unattended \
    -nullrhi \
    -ExecutePythonScript="$FORGE_UE_INIT" \
    > "$LOG_DIR/ue5.log" 2>&1 &
UE_PID=$!
log "UE5 launched, PID=$UE_PID, log=$LOG_DIR/ue5.log"

# Wait for bridge socket to come up
log "Waiting up to 60s for bridge socket on :8765..."
for i in $(seq 1 60); do
    if ss -tlnp 2>/dev/null | grep -q ":8765"; then
        log "Bridge socket UP after ${i}s"
        break
    fi
    sleep 1
done

if ! ss -tlnp 2>/dev/null | grep -q ":8765"; then
    log "FATAL: bridge socket did not come up in 60s — check $LOG_DIR/ue5.log"
    exit 3
fi

# Local ping
log "Step 8: local ping test"
"$FORGE_HOME/.venv/bin/python" "$FORGE_HOME/scripts/connect.py" --host 127.0.0.1 ping

log "=== Forge UE5 provisioning COMPLETE ==="
log "Bridge live on :8765"
log "UE5 PID: $UE_PID (log: $LOG_DIR/ue5.log)"
log ""
log "From your phone, tunnel and ping:"
log "  ssh -L 8765:localhost:8765 \$USER@\$HOST -fN"
log "  python3 ~/mcli-forge/scripts/connect.py --host 127.0.0.1 ping"
