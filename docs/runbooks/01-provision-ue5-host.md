# Runbook: Provision UE5 Cloud Host

**Goal:** Stand up a persistent cloud VM with Unreal Engine 5.8 + Cesium + Forge bridge running. Reachable from MobileCLI on Robert's phone for AI-driven world authoring.

**Phase:** 0
**Backlog item:** F-001
**Estimated wall-clock:** 60-90 min on first run, ~30 min on re-provisions

## Prerequisites checklist

| What | How to verify | Where to fix |
|---|---|---|
| GPU compatible with UE5 | RTX-class, Turing (2018+) or newer, ≥16GB VRAM | Lightning L4 = ✅ Ada Lovelace 24GB. Kaggle P100 = ❌ Pascal. |
| Linux host (Ubuntu 22.04 or 24.04 recommended) | `lsb_release -a` | Lightning Studios ship Ubuntu by default |
| Disk space ≥ 200GB (UE5 install ~50GB + Cesium tile cache + assets) | `df -h /` | Pick a Studio with adequate disk |
| GitHub credentials configured on host | `gh auth status` | `gh auth login` |
| Network: outbound HTTPS, SSH inbound for tunneling | `curl -I https://github.com` + `ss -tlnp \| grep :22` | Lightning Studios expose 22 + custom ports |

## Step 1 — Provision the host

### Option A: Lightning AI Studio (preferred — persistent VM)

```bash
# From Lightning AI web UI (one-time manual step):
# 1. Create new Studio: "mcli-forge-ue5"
# 2. Select GPU: L4 (24GB) or A10G (24GB) — pick whatever's available
# 3. Storage: 200GB persistent
# 4. Base image: PyTorch 2.x on Ubuntu 22.04
# 5. Launch + record the SSH endpoint
```

### Option B: Vast.ai (one-shot, cheap)

```bash
# Filter for: NVIDIA L4 / A10G / RTX 4090, ≥24GB VRAM, ≥200GB disk, Ubuntu 22.04
# Pick instance with verified-host badge, public IP, port 8765 forwardable
# Rent on-demand, record SSH endpoint
```

### Option C: RunPod (similar to Vast, more polished)

```bash
# Pod template: "PyTorch 2.x" on RTX 4090 or L40S
# Expose port 8765
# Persistent storage
```

### Option D: Robert's own desktop

```bash
# If you have an RTX desktop, this is fastest + free
# Just need SSH server enabled, port 8765 reachable from phone (via Tailscale if at home, public IP/VPN otherwise)
# Confirm GPU:
nvidia-smi
# Confirm OS:
lsb_release -a
```

**Record the host SSH endpoint as:** `FORGE_HOST_IP` and `FORGE_HOST_USER`.

## Step 2 — Run the provisioning script on the host

```bash
# From the host (via SSH from your phone):
ssh $FORGE_HOST_USER@$FORGE_HOST_IP

# Clone the repo
git clone https://github.com/MobileDevCLI/mcli-forge ~/mcli-forge
cd ~/mcli-forge

# Run the provisioning script
bash scripts/provision-ue5.sh
```

The script (see `scripts/provision-ue5.sh`) does:

1. Installs prerequisites: build-essential, libssl, OpenGL, Vulkan drivers, Python 3.11
2. Downloads Unreal Engine 5.8 Linux binaries from Epic (requires Epic Games account — sets up via gh secret if available, or prompts once)
3. Installs Cesium for Unreal plugin
4. Installs MetaHuman + Quixel Megascans plugins
5. Sets up the Forge bridge as a UE Python extension
6. Configures Pixel Streaming for remote viewport
7. Starts the bridge socket on :8765
8. Confirms with a smoke test

## Step 3 — Connect from your phone

```bash
# On your phone (Termux):
ssh -L 8765:localhost:8765 $FORGE_HOST_USER@$FORGE_HOST_IP -fN
# Now port 8765 on phone tunnels to bridge on host

# Test:
python3 ~/mcli-forge/scripts/connect.py --host 127.0.0.1 ping
# Expect: {"status": "ok", "result": {"pong": true}}
```

If `pong: true` returns, the bridge is live and AI on your phone can now dispatch verbs into the UE editor running on cloud GPU.

## Step 4 — First action

```bash
# Load an empty UE scene via the bridge
python3 ~/mcli-forge/scripts/connect.py --host 127.0.0.1 \
  dispatch '{"verb":"load_scene","params":{"path":"/Game/StarterContent/Maps/Minimal_Default"}}'
```

The host should report a screenshot was captured at `~/mcli-forge/captures/latest.png`. Pull it back to your phone:

```bash
scp $FORGE_HOST_USER@$FORGE_HOST_IP:~/mcli-forge/captures/latest.png /sdcard/Download/
termux-open /sdcard/Download/latest.png
```

You should see an empty UE scene.

## Step 5 — Promotion to autonomous mode

Once Step 4 works:

```bash
# Start the orchestrator daemon (will run continuously)
ssh $FORGE_HOST_USER@$FORGE_HOST_IP "cd ~/mcli-forge && python3 -m forge.director.daemon &"
```

The daemon reads `backlog/queue.jsonl` and starts dispatching actions per the autonomous growth loop.

## Failure recovery

| Symptom | Probable cause | Fix |
|---|---|---|
| `connection refused` on port 8765 | UE not started OR bridge extension not loaded | check UE log at `~/Unreal/Saved/Logs/`, restart UE with `-ForgeExtension` flag |
| `Cannot find module unreal` in bridge | Bridge Python not running inside UE | bridge must be loaded as UE Python extension, not standalone |
| Black screenshot returned | UE rendering not initialized | wait 30s after UE launch, retry |
| OOM during scene load | VRAM exhausted | reduce Nanite settings via `set_render_quality` verb, or upgrade to ≥24GB GPU |
| MetaHuman fails to load | Quixel Bridge plugin not signed in | run `unreal-mh-signin` script on host with Epic credentials |

## Cost monitoring

- Lightning L4: ~$0.40-0.80/hr active, ~$0.10/hr idle (Studio paused) → ~$50-150/month with auto-pause
- Vast.ai L4: ~$0.30/hr active, no idle billing if instance stopped → pay only when running
- RunPod RTX 4090: ~$0.69/hr active → ~$500/month if 24/7

Auto-pause the Studio when not actively building. The orchestrator daemon should signal pause-eligible idle periods.

## Security notes

- Bridge socket (:8765) should NOT be exposed publicly — only over SSH tunnel
- Store host SSH key in `~/.ssh/forge_host.key` mode 600
- Epic Games credentials go in `~/.config/forge/epic.json` mode 600
- Never commit these files (they're in `.gitignore`)

## What lives where after this is set up

| Path on host | What |
|---|---|
| `~/mcli-forge/` | This repo |
| `~/UnrealEngine/` | UE5 Editor install (~50GB) |
| `~/forge-worlds/` | USD + uproject files for active worlds |
| `~/forge-captures/` | Viewport screenshots returned to AI for vision feedback |
| `~/forge-cesium-cache/` | Cesium 3D Tiles cache (~50-200GB depending on regions loaded) |
| `~/forge-logs/` | Bridge + UE + director daemon logs |

## When this is done

- Phase 0 deliverable F-001 → ✅
- Update backlog: F-001 status = completed
- Director (Robert) confirms via SSH tunnel + ping success
- Proceed to F-002 (load forge-bridge as Kit extension)
