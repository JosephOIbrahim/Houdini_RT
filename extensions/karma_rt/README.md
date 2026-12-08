# KarmaRT v3.1

**Zero-restart Solaris / Karma XPU & CPU lookdev accelerator for Houdini 22 — designed for ADHD-friendly focus, 23 custom dark-UI SVG icons, and guaranteed MaterialX visibility.**

- **56×–60× faster** interactive viewport lookdev on RTX 4090 (`~203 ms` vs `~11,480 ms` reference via Houdini `22.0.504` `husk`)
- **Materials Always Show on RT**: Auto-enables Houdini 22 `showMaterials`, `showRenderPurpose`, `Smooth` shading, and `Scene Lights`
- **0 Recooks · 0 LOP Nodes Added · 0 Restarts**: Authors strictly into session-only `LOP:Custom` and strips cleanly before `.hip` saves

---

## 30-Second Quick Start

```powershell
# 1. Install the Houdini 22 package (registers 23 SVGs on HOUDINI_UI_ICON_PATH + XPU turbo env)
python tools/install_package.py --quarantine-legacy --xpu-turbo-env
```

1. Open **Houdini 22** (`22.0.429` or `22.0.504+`) and switch to the **Solaris** desktop.
2. Open **Karma RT** from the **Karma RT** shelf or **New Pane Tab Type → Karma RT**.
3. Click the big green **`Enable RT · Karma XPU`** hero button — your viewport switches immediately with **materials ON** and your production `karmarendersettings` untouched.

> [!TIP]
> **Materials ever look grey, wireframe, or clay-stuck?**
> Look at the top of the panel: whenever viewport materials or Render Purpose are disabled (or suppressed by Clay / Unlit / Proxy mode), an amber **`Show Materials`** alert bar appears automatically. **1 click** runs `ensure_materials_visible()` and restores full MaterialX shading.

---

## Diagram 1 — 1-Click Artist Flow & Material Visibility Guarantee

```mermaid
flowchart LR
    classDef action fill:#164e39,stroke:#22c55e,color:#dcfce7,stroke-width:2px
    classDef guard fill:#15425c,stroke:#38bdf8,color:#e0f2fe,stroke-width:2px
    classDef engine fill:#1e293b,stroke:#818cf8,color:#f8fafc,stroke-width:2px
    classDef alert fill:#422b08,stroke:#f59e0b,color:#fde68a,stroke-width:2px
    classDef safe fill:#1e293b,stroke:#34d399,color:#ecfdf5,stroke-width:2px

    CLICK["1. Click Enable RT Hero Toggle"]:::action --> MAT["2. Material Guard: Materials ON + Render Purpose + Smooth"]:::guard
    MAT --> OV["3. Session LOP:Custom Overrides (Zero Restart, 0 Recooks)"]:::guard
    OV --> VIEW["4. Live Viewport: Karma XPU (56x) / Karma CPU (~20x)"]:::engine

    SUPP["Clay / Unlit / Proxy Active"]:::alert --> BAR["Amber Alert Bar: 1-Click Show Materials"]:::alert
    BAR --> MAT

    STAGE["Solaris /stage LOP Graph"]:::safe --> DISK["Disk Render & .hip Save (100% Untouched)"]:::safe
    STAGE --> VIEW
```

---

## Empirical RTX 4090 Speedup (Houdini `22.0.504` `husk`)

| Mode | Resolution / Samples | Pure Trace Time | Speedup vs Production |
| :--- | :--- | ---: | ---: |
| **Production Reference** | `1280×720`, `128` spp, Variance | ~11,480 ms | `1.0×` |
| **v1.0 Live Draft** | `1280×720`, `16` spp | ~918 ms | `12.5×` |
| **v3.1 Live Draft + 50% Res Scale** | `640×360`, `9` spp, OptiX | **~203 ms** | **`56×` faster** |
| **v3.1 Clay / Headlight AO** | `640×360`, `9` spp, `head_ao_samples=4` | **~190 ms** | **`60×` faster** |
| **Karma CPU (`Path Traced` + 50%)** | `640×360`, `9` spp, `Path Traced` | **~392 ms** | **`~20×` faster** than CPU Variance |

---

## Diagram 2 — ADHD-Ergonomic Panel Map (`panel.py`)

Built around **three attention layers** with `23` bundled `24×24` dark-UI SVGs and zero right-edge clipping (`345 px` outer min-width, `<= 305 px` inner layout):

```mermaid
flowchart TD
    classDef primary fill:#15425c,stroke:#38bdf8,color:#e0f2fe,stroke-width:2px
    classDef alert fill:#422b08,stroke:#f59e0b,color:#fde68a,stroke-width:2px
    classDef safe fill:#164e39,stroke:#22c55e,color:#dcfce7,stroke-width:2px
    classDef drawer fill:#27272a,stroke:#71717a,color:#f4f4f5,stroke-width:1.5px

    subgraph T0 ["Layer 1: Always Visible (Zero Hunting)"]
        direction LR
        HUD["Top HUD: GPU / VRAM / OptiX + Delegate Pill"]:::primary
        HERO["Hero Toggle: Enable RT / RT ON + XPU-CPU Selector"]:::safe
        PRESETS["5 Preset Cards (2x2 + Clay Silhouette)"]:::primary
        CTRL["2x2 Session Grid + Restore Scene / Emergency Reset"]:::safe
    end

    subgraph ALERTS ["Layer 2: Auto-Appearing Smart Bars (Hidden When Clear)"]
        direction LR
        MATBAR["Amber Show Materials Bar (1-Click Recover)"]:::alert
        TWBAR["Cyan Active Tweaks Strip (1-Click Clear Tweaks)"]:::primary
        CAMBAR["Amber Camera Lock Bar (Unlock Orbit Copy)"]:::alert
        ENVSAFE["Emerald Badge: Final Render Untouched"]:::safe
    end

    subgraph DRAWERS ["Layer 3: Collapsed Drawers (Zero Visual Clutter)"]
        direction LR
        D0["Stage Boosters & Tweaks [N active]: Crop, Res, Light, Proxy, Ray Clamp, 4x2 Stage Grid"]:::drawer
        D1["Preview Diff & Scene Advisor: Dry-Run USD Diff + 11 Detectors + Quick-Fixes"]:::drawer
        D2["TD Diagnostics & Ledger: Preflight Doctor + JSONL Timing Metrics"]:::drawer
    end

    T0 --> ALERTS --> DRAWERS
```

---

## Presets At a Glance

| Panel Button | ID | Target Engine | What It Does | Materials Visible |
| :--- | :--- | :--- | :--- | :--- |
| **Live Draft (`9 spp`)** | `live_draft` | `Karma XPU` / `CPU` | Fast lookdev: Proxy `3`, `9` spp, `Path Traced`, OCIO var `0.05`, firefly clamp (`4.0`), `mtlx_imagewidth=2.0`, `instantaneousShutter=True`, AI denoise | **Yes** (enforced) |
| **Lookdev (`36 spp`)** | `interactive_lookdev` | `Karma XPU` / `CPU` | Balanced quality: Proxy `2`, `36` spp, Light Tree, OCIO var `0.02`, firefly clamp (`10.0`), shot DoF honored, AI denoise | **Yes** (enforced) |
| **Final Parity (`Full 1:1`)** | `final_parity` | `Karma XPU` / `CPU` | Clears session overrides, Focus Crop & Res Scale; enables procedurals & render purpose for disk parity | **Yes** (enforced) |
| **Vulkan (`Houdini VK`)** | `vulkan_layout` | `Houdini VK` | Clears Karma overrides and enables Houdini VK raytracing, denoising & fast interactive nav | Viewport native |
| **Clay / Headlight AO** | `clay_headlight` | `Karma XPU` / `CPU` | Fast silhouette lighting check (`Headlight`, `head_ao_samples=4`, `head_ao_distance=5.0`) without touching lights | Suppressed (`Show Materials` bar appears) |

---

## Diagram 3 — Zero-Restart `LOP:Custom` & `.hip` Save Sequence

```mermaid
sequenceDiagram
    participant Artist
    participant UI as KarmaRT Panel / Shelf / Radial
    participant Ctrl as KarmaSessionController
    participant Viewer as Houdini 22 SceneViewer
    participant Layer as LOP:Custom Sdf.Layer
    participant Hip as HipLifecycleGuard

    Artist->>UI: Click Enable RT or Preset
    UI->>Ctrl: activate_preset() / toggle()
    Ctrl->>Viewer: showMaterials(True), showRenderPurpose(True), Smooth shading
    Ctrl->>Layer: Atomic Sdf.ChangeBlock write (karma_rt_session_owner)
    Layer-->>Ctrl: Verify zero restartrendersettings (~2.6 ms, cook delta = 0)
    Layer-->>Viewer: Live Hydra update (zero delegate restart)
    Ctrl-->>UI: Push SessionSnapshot (materials_visible, active_tweaks)

    Note over Hip,Layer: Before .hip save: strips owned specs -> clean .hip -> restores session
```

> [!IMPORTANT]
> **Why `.hip` Files Stay 100% Pure:**
> `HipLifecycleGuard` strips all `karma_rt_session_owner`-stamped specs before any `.hip` / `.hiplc` save writes to disk and restores your interactive session seamlessly right after the save finishes.

---

## Diagram 4 — Session Controller & Zero-Churn Auto-Turbo FSM

```mermaid
stateDiagram-v2
    [*] --> READY_OFF
    READY_OFF --> PREVIEW_DIFF : Dry-run preview
    PREVIEW_DIFF --> READY_OFF : Cancel preview
    READY_OFF --> ACTIVE_IDLE : Activate preset or Hero RT
    PREVIEW_DIFF --> ACTIVE_IDLE : Apply verified overrides

    ACTIVE_IDLE --> ACTIVE_IDLE : Show Materials or Clear Tweaks
    ACTIVE_IDLE --> ACTIVE_TURBO_INTERACT : Camera tumble or stage edit
    ACTIVE_TURBO_INTERACT --> ACTIVE_IDLE : 300ms settle hysteresis

    ACTIVE_IDLE --> ACTIVE_PAUSED : Pause viewport
    ACTIVE_PAUSED --> ACTIVE_IDLE : Resume viewport

    ACTIVE_IDLE --> ACTIVE_DISK_RENDER_YIELD : Yield VRAM for disk render
    ACTIVE_DISK_RENDER_YIELD --> ACTIVE_IDLE : Resume after disk render

    ACTIVE_IDLE --> EXTERNAL_TAKEOVER : Native delegate menu changed
    EXTERNAL_TAKEOVER --> READY_OFF : Strip owned specs and release lease

    ACTIVE_IDLE --> RESTORING : Restore Scene or Emergency Reset
    ACTIVE_TURBO_INTERACT --> RESTORING : Restore Scene or Emergency Reset
    ACTIVE_PAUSED --> RESTORING : Restore Scene or Emergency Reset
    ACTIVE_DISK_RENDER_YIELD --> RESTORING : Restore Scene or Emergency Reset
    DEGRADED --> RESTORING : Emergency Reset
    RESTORING --> READY_OFF : Restore prior delegate, materials, and grids
```

---

## Deep-Dive Reference (Expandable)

<details>
<summary><strong>Zero-Restart Speed Boosters, Lighting Diagnostics & H22 Stage Controls</strong></summary>

1. **Zero-Restart Focus Crop (`dataWindowNDC`) & Session Resolution Scale (`resolution`):** Crop to `Center 50%` (`4×` fewer pixels) or `Center 33%` (`9×` fewer pixels) and scale viewport resolution (`100%`, `75%`, `50%`, `25%`) strictly on `LOP:Custom`.
2. **5 Lookdev Lighting Diagnostic Modes (`set_lighting_mode`):** Zero-restart switching between **Scene Lights**, **Headlight AO**, **Studio Dome** (`'Dome Light'`), **Emissive Only**, and **Unlit Albedo** (`disable_lighting=True`).
3. **Proxy Geometry Purpose Toggle & Opt-In Ray-Budget Clamp:** Switch Hydra `includedPurposes` between `render` and `proxy` zero-restart, plus opt-in single-restart **Ray Clamp** (`overrideobject` + `karma:object:*` bounce limits) for heavy glass or volumes.
4. **Solaris Stage Boosters (`4×2` Grid):** **Freeze** (`setSceneGraphStageLocked`), **Pin** (`panesFollowCurrentNode=False`), **Payloads** (`LopViewportLoadMasks`), **BBox** (`setDrawMode(..., 'bounds')`), non-destructive **Solo Geo / Solo Lights / Unsolo**, and Solaris **Gallery** launcher.
5. **Zero-Churn Auto-Turbo & Live GPU Telemetry:** Reuses cached `SessionSnapshot` objects when idle (`0` allocations, `0` idle CSS repolishes), probes live `nvidia-smi` + Houdini 22 OptiX cache, offers 1-click **`OptiX`** pre-compile (`karma_precompile_xpu`), and auto-guards against double denoising when USD `husk:orderedImageFilters` are active.
6. **Multi-RenderPass & 11-Detector Scene Advisor:** Binds `LOP:Custom` overrides to `viewer.currentRenderPass()`, inspects stage bottlenecks with `StageAdvisorCache` (`scan_ms ~2.8 ms`), offers 1-click zero-restart Quick-Fixes, and includes an **A/B Snapshot Comparator**.

</details>

<details>
<summary><strong>Installer Flags & Dual-H22 QA Verification Commands (59 / 59 PASS)</strong></summary>

### Installer Options (`tools/install_package.py`)

```powershell
# Preview package changes without writing to disk:
python tools/install_package.py --dry-run --quarantine-legacy --xpu-turbo-env

# Install karma_rt.json + 23 SVGs (HOUDINI_UI_ICON_PATH) + XPU env vars:
python tools/install_package.py --quarantine-legacy --xpu-turbo-env

# Optional: Dedicate Karma XPU strictly to OptiX GPU(s) and cap shader texture res:
python tools/install_package.py --quarantine-legacy --xpu-turbo-env --gpu-only --max-tex-res 2048
```

### Verification Gates

```powershell
# Dual-build headless + offscreen Qt6 + 23/23 icon readiness suite (24/24 PASS on both):
$env:QT_QPA_PLATFORM = "offscreen"
& "$env:HFS/bin/hython.exe" tests/run_all.py

# Automated live Houdini 22 GUI smoke + .hiplc purity gate (10/10 PASS):
Remove-Item Env:QT_QPA_PLATFORM -ErrorAction SilentlyContinue
& "$env:HFS/bin/hython.exe" tools/run_live_gui_smoke.py
```

</details>
