# KarmaRT v3.1

**Zero-restart Solaris / Karma XPU & CPU real-time lookdev accelerator for Houdini 22 — designed for artist clarity, ADHD-friendly ergonomics, and guaranteed material visibility.**

KarmaRT v3.1 transforms Houdini 22 Solaris interactive lookdev using SideFX-documented, zero-restart Karma IPR physics levers—without creating LOP nodes, touching `hou.LopPostLayer`, or mutating production `karmarendersettings` parameters.

---

## What's New in v3.1 (Artist UX, Icon Readiness & Karma XPU/CPU Material Visibility)

1. **Guaranteed Material Visibility on Karma XPU & CPU:** Uses verified Houdini 22 `hou.SceneViewer` APIs (`showingMaterials`/`showMaterials`, `showingRenderPurpose`/`showRenderPurpose`, `showingProxyPurpose`/`showProxyPurpose`) plus automatic smooth-shading recovery (`hou.glShadingType.Smooth`) whenever RT presets are activated—preventing grey/clay-stuck or hidden-material viewports across Karma XPU, Karma CPU, and HoudiniRT.
2. **1-Click `Show Materials` Recovery & Auto-Appearing Alert Bar:** Surfaces an unmistakable amber alert strip (`Materials suppressed in viewport -> [Show Materials]`) and matching shelf/controller `ensure_materials_visible()` action whenever viewport materials or Render Purpose are disabled (or suppressed by Clay/Unlit diagnostics).
3. **ADHD-Ergonomic Panel Hierarchy (`panel.py`):**
   - **Hero 1-Click RT Toggle (`Enable RT` <-> `RT ON · Engine`):** Large primary button at the top of Tier 0 paired with a live-switching `Karma XPU` / `Karma CPU` Engine selector.
   - **Working-Memory Active Tweaks Strip (`Clear Tweaks`):** Auto-appearing status bar summarizing active temporary modifiers (`Crop`, `Res`, `Light`, `Proxy`, `Freeze`, `Pin`, `Solo`) with a 1-click `reset_tweaks()` reset.
   - **Progressive Disclosure Drawer (`Stage Boosters & Shading Tweaks`):** Moves secondary crop, resolution scale, lighting diagnostics (on a full-width readable row so `"Scene Lights"` never truncates), purpose, ray-clamp, and 2×4 stage controls into a collapsible drawer with an `[N active]` counter badge.
4. **23 Bundled Semantic Dark-UI SVG Icons (`houdini/config/Icons`):** Eliminates all 9 Houdini 22 missing stock icon names by bundling crisp `24×24` SVGs (`karmart_*.svg`), registering `HOUDINI_UI_ICON_PATH` (`prepend`), and attaching semantic color-coded `QIcon`s across every panel button, shelf tool, and radial menu item.

---

## Empirical RTX 4090 Speedup (Measured via Houdini 22.0.504 `husk`)

| Mode | Resolution / Samples | Pure Trace Time | Speedup vs Production |
| :--- | :--- | ---: | ---: |
| **Production Reference** (1280×720) | 128 spp, Variance | ~11,480 ms | 1.0× |
| **v1.0 Live Draft** | 1280×720, 16 spp | ~918 ms | 12.5× |
| **v2.0 Live Draft + 50% Res Scale** | 640×360, 9 spp, OptiX | **~203 ms** | **56× faster** (4.5× over v1.0) |
| **v2.0 Clay / Headlight AO** | 640×360, 9 spp, AO=4 | **~190 ms** | **60× faster** |
| **Karma CPU v2.0 Path Traced + 50%** | 640×360, 9 spp, `Path Traced` | **~392 ms** | **~20× faster** than CPU Variance |

---

### v3.0 Latency, Lookdev Utility & Advisor Foundation

1. **Zero-Churn Auto-Turbo & Zero-Notify `LOP:Custom` Reads:** `tick_auto_turbo()` reuses cached `SessionSnapshot` objects when idle (0 allocations), `_set_dynamic_prop()` skips Qt stylesheet repolishes unless properties change (66/s -> 0/s idle), and read-only `LOP:Custom` checks use `viewportOverridesLayer(Custom)` with zero viewer notifications.
2. **Expanded Zero-Restart IPR & Dynamic OCIO:** Adds `karma:global:guiding_enable=False`, `screendoorlimit` (`2` Draft / `1` Turbo), `light_sampling_quality` (`0.75` Draft / `0.5` Turbo), `mtlx_imageblur=0.01` + `pixelfilter='box'` during Auto-Turbo, plus live `hou.Color.ocio_defaultDisplay()` / `ocio_defaultView()` resolution for custom studio `$OCIO` configs.
3. **1-Click Lookdev Lighting Diagnostic Modes (`set_lighting_mode`):** Zero-restart switching between **Scene Lights**, **Headlight AO**, **Studio Dome** (`'Dome Light'`), **Emissive Only**, and **Unlit Albedo** (`disable_lighting=True`).
4. **Proxy Geometry Purpose Toggle & Opt-In Ray-Budget Clamp:** Switch Hydra `includedPurposes` between `render` and `proxy` zero-restart, plus opt-in single-restart **Ray Clamp** (`overrideobject` + float `karma:object:*` bounce/volume limits) for heavy glass or VDB shots.
5. **Non-Destructive USD Payload Isolation & DrawMode BBox Proxies:** Isolate heavy USD payloads via `hou.LopViewportLoadMasks` and switch background assemblies to bounding boxes via `LopViewportOverrides.setDrawMode(..., 'bounds')`—all stripped cleanly before `.hip` saves.
6. **Multi-RenderPass Awareness & SideFX OptiX Kernel Pre-Compiler:** Binds `LOP:Custom` overrides to `viewer.currentRenderPass()`'s `RenderSettings` prim and adds a 1-click **Warm OptiX** launcher (`karma_precompile_xpu.run_interactive()`) when the Houdini 22 OptiX cache is cold.
7. **Stage-Serial Cached Advisor, 1-Click Quick-Fixes & A/B Snapshot Compare:** Detects active spatial path guiding, non-tiled raster textures (`.png`/`.jpg`/`.tif`/`.tga`), and open shutter motion blur with inline 1-click zero-restart viewport fixes, `StageAdvisorCache`, Render Gallery opener, and a non-modal **A/B Snapshot Comparator**.

### v2.0 Physics Foundation Retained

1. **Active Indirect Firefly Clamping Fix:** Authors `karma:global:colorlimitindlinked = False` alongside `karma:global:colorlimitindirect` (fixing the silent no-op where Karma ignores `colorlimitindirect` when `colorlimitindlinked` stays `True`).
2. **20× Karma CPU Parity (`convergence_mode = 'Path Traced'`):** Eliminates Karma CPU Variance-mode adaptive overhead during interactive viewport sessions.
3. **Square-Aligned Primary Sampling + Perceptual OCIO Variance Oracle:** Aligns presets to `9` spp (Live Draft / Clay) and `36` spp (Interactive Lookdev) with `ociomode = 1` perceptual display-space variance stopping.
4. **Zero-Restart Bandwidth & Motion Suppressors:** Authors `karma:global:mtlx_imagewidth` (`2.0` Draft / `3.0` Auto-Turbo), `karma:global:offscreenquality` (`0.02` Draft / `0.05` Lookdev vs `0.1` default), and `instantaneousShutter = True` (collapses motion blur without triggering `disableMotionBlur`'s Hydra restart!).
5. **Clay / Headlight AO Preset (`clay_headlight`):** Instant zero-restart silhouette & layout shading via `karma:global:override_lighting = 'Headlight'` (`head_ao_samples=4`, `head_ao_distance=5.0`) without touching scene lights.
6. **Zero-Restart Focus Crop (`dataWindowNDC`) & Session Resolution Scale (`resolution`):** Crop to Center 50% (4× fewer pixels) or Center 33% (9× fewer pixels) and scale viewport resolution (`100%`, `75%`, `50%`, `25%`) strictly on `LOP:Custom`—production resolution stays 100% untouched.
7. **Live NVIDIA GPU / Driver / VRAM Eviction & OptiX Cache Telemetry (`hardware.py`):** TTL-cached `nvidia-smi` + `%LOCALAPPDATA%\NVIDIA\OptixCache\Houdini22.0` inspection right in the top HUD with color-coded VRAM pressure warnings.
8. **Double-Denoiser Protection:** Automatically detects Houdini 22 USD `husk:orderedImageFilters` (`HoudiniImageFilterList`) and suppresses duplicate `karma:global:imagefilter` denoising.
9. **Solaris Stage Acceleration Controls:** 1-click **Freeze VP** (`setSceneGraphStageLocked`), **Pin Stage** (`hou.lop.setPanesFollowCurrentNode(False)`), and non-destructive **Solo Geo / Solo Lgt / Unsolo** (`LopViewportOverrides.setSoloGeometry` / `setSoloLights`—avoiding `setActive(False)` USD recomposition stalls).
10. **Expanded 11-Detector H22 Scene Bottleneck Advisor:** Adds read-only checks for Principled/VEX XPU shader fallbacks, flat `>500`-sibling prim hierarchies, Gaussian Splat shadow/indirect cost, multi-light non-Light-Tree overhead, double-denoiser conflicts, cold OptiX kernel cache, and live GPU VRAM eviction risk.

---

## How Non-Destructive `LOP:Custom` Overrides Work

```mermaid
flowchart TD
    LOP["Solaris /stage LOP Graph (karmarendersettings = 128 spp, 1280x720)"]
    PROD["Production USD Stage (apply_viewport_overrides = False)"]
    CUSTOM["Session-Only LOP:Custom Layer (karma_rt_session_owner provenance)"]
    VP["Viewport Composed Stage (apply_viewport_overrides = True)"]
    KARMA["Karma XPU / CPU Interactive IPR (Zero Hydra Restarts, 0 Recooks)"]
    DISK["USD Render ROP / husk Disk Output (100% Untouched)"]
    GUARD["HipLifecycleGuard (BeforeSave Strip -> Clean .hip -> AfterSave Restore)"]

    LOP --> PROD
    PROD --> DISK
    PROD --> VP
    CUSTOM --> VP
    VP --> KARMA
    GUARD -. Strips owned specs on save .-> CUSTOM
```

KarmaRT strictly authors viewport overrides into Houdini's session-only **`LOP:Custom`** layer (`hou.lopViewportOverridesLayer.Custom`), never into your LOP graph or `karmarendersettings` node parameters:

1. **Zero LOP Node Creation & Zero Recooks:** Your `/stage` graph, display flags, `cookCount()`, and production `UsdRender.Settings` parameters remain untouched.
2. **Zero-Restart Guard (`UsdRenderers.json`):** Every preset and modifier is validated against Houdini 22's live `BRAY_HdKarma_base.restartrendersettings` / `restartcamerasettings` rules.
3. **Provenance-Stamped & Reversible:** Every USD attribute spec authored by KarmaRT carries `customData["karma_rt_session_owner"]`. Restoring surgically deletes **only** KarmaRT-owned specs while preserving any artist-authored `LOP:Custom` overrides.
4. **Automatic `.hip` Save/Load Hygiene (`HipLifecycleGuard`):** Strips KarmaRT session specs before saving to disk, re-applies seamlessly after save, and sweeps any orphans on load.
5. **Houdini `22.0.429` Reference Grid Guard:** Automatically hides and restores viewport reference plane and orthographic grids strictly on Houdini `22.0.429` when Clean Overlays are active.

---

## Session Controller & Auto-Turbo State Machine

```mermaid
stateDiagram-v2
    [*] --> READY_OFF
    READY_OFF --> PREVIEW_DIFF : preview_preset (read-only)
    PREVIEW_DIFF --> READY_OFF : cancel
    READY_OFF --> ACTIVE_IDLE : activate_preset (LOP Custom)
    PREVIEW_DIFF --> ACTIVE_IDLE : apply_verified

    ACTIVE_IDLE --> ACTIVE_TURBO_INTERACT : camera tumble or stage edit
    ACTIVE_TURBO_INTERACT --> ACTIVE_IDLE : 300ms quiet settle (self-echo suppressed)

    ACTIVE_IDLE --> ACTIVE_PAUSED : pause viewport
    ACTIVE_PAUSED --> ACTIVE_IDLE : resume viewport

    ACTIVE_IDLE --> ACTIVE_DISK_RENDER_YIELD : yield VRAM for disk render
    ACTIVE_DISK_RENDER_YIELD --> ACTIVE_IDLE : resume after disk render

    ACTIVE_IDLE --> EXTERNAL_TAKEOVER : artist switches delegate in native menu
    EXTERNAL_TAKEOVER --> READY_OFF : clean owned specs and drop lease

    ACTIVE_IDLE --> RESTORING : restore or emergency_reset
    ACTIVE_TURBO_INTERACT --> RESTORING : restore or emergency_reset
    ACTIVE_PAUSED --> RESTORING : restore or emergency_reset
    ACTIVE_DISK_RENDER_YIELD --> RESTORING : restore or emergency_reset
    DEGRADED --> RESTORING : restore or emergency_reset
    RESTORING --> READY_OFF : restore prior delegate and clear overrides
```

## Zero-Restart Override Apply Sequence

```mermaid
sequenceDiagram
    participant Artist
    participant UI as PySide6 Panel / Shelf
    participant Ctrl as KarmaSessionController
    participant Guard as UsdRenderers.json Guard
    participant Layer as LOP Custom Sdf.Layer
    participant Karma as Karma XPU / CPU Delegate

    Artist->>UI: Click Live Draft / Crop 50% / Res 50%
    UI->>Ctrl: activate_preset() / set_focus_crop()
    Ctrl->>Guard: Validate zero restartrendersettings & check USD Image Filters
    Guard-->>Ctrl: Verified zero-restart override batch
    Ctrl->>Layer: Atomic Sdf.ChangeBlock write (stamped karma_rt_session_owner)
    Layer-->>Ctrl: Readback verify (apply ~1.7 ms, cookCount delta = 0)
    Layer-->>Karma: Live Hydra update (zero delegate restart)
    Ctrl-->>UI: Emit SessionSnapshot (Emerald Safety Badge + Live GPU HUD)
```

---

## Presets & Auto-Turbo

| Preset | ID | Target Delegate | Viewport Behavior | Zero-Restart |
| :--- | :--- | :--- | :--- | :--- |
| **Live Draft (Max FPS)** | `live_draft` | Karma XPU / CPU | Proxy `3`, `9` spp, `Path Traced`, OCIO var `0.05`, `colorlimitindlinked=False` + `4.0`, `mtlx_imagewidth=2.0`, `offscreenquality=0.02`, DoF off, `instantaneousShutter=True`, live AI denoise | Yes |
| **Interactive Lookdev** | `interactive_lookdev` | Karma XPU / CPU | Proxy `2`, `36` spp, `Path Traced`, OCIO var `0.02`, Light Tree, `colorlimitindlinked=False` + `10.0`, `offscreenquality=0.05`, DoF honored, live AI denoise | Yes |
| **Clay / Headlight AO** | `clay_headlight` | Karma XPU / CPU | Proxy `3`, `9` spp, `override_lighting='Headlight'`, `head_ao_samples=4`, `head_ao_distance=5.0`, scene lights untouched | Yes |
| **Final Parity** | `final_parity` | Karma XPU / CPU | Clears session overrides, Focus Crop & Res Scale; enables Hydra procedurals & render purpose for 1:1 disk parity | Yes |
| **Vulkan RT Layout** | `vulkan_layout` | Houdini VK | Clears Karma overrides, switches to Houdini VK with raytracing, denoising, and fast interactive nav | Yes |

---

## Installation (Houdini 22 on Windows)

```powershell
# Preview changes without writing to disk:
python tools/install_package.py --dry-run --quarantine-legacy --xpu-turbo-env

# Install karma_rt.json + SideFX-recommended XPU blending/sparse-texture env vars + quarantine legacy HoudiniRT:
python tools/install_package.py --quarantine-legacy --xpu-turbo-env

# Optional: Also dedicate Karma XPU strictly to OptiX GPU(s) (KARMA_XPU_DEVICES=optix) or cap shader textures:
python tools/install_package.py --quarantine-legacy --xpu-turbo-env --gpu-only --max-tex-res 2048
```

---

## Verification Commands

```powershell
# Full headless suite on Houdini 22.0.504 and 22.0.429:
& "C:\Program Files\Side Effects Software\Houdini 22.0.504\bin\hython.exe" tests/run_all.py
& "C:\Program Files\Side Effects Software\Houdini 22.0.429\bin\hython.exe" tests/run_all.py

# Automated live Houdini 22 GUI smoke + screenshot verification:
& "C:\Program Files\Side Effects Software\Houdini 22.0.504\bin\hython.exe" tools/run_live_gui_smoke.py
```
