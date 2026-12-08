<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
  <img src="assets/logo/logo-light.svg" alt="HoudiniRT" width="360">
</picture>

# HoudiniRT & KarmaRT for Houdini 22 Solaris

**Real-time Solaris lookdev two ways: a `56×–60×` faster non-destructive Karma XPU / CPU session accelerator (`KarmaRT v3.1.0`) + an open Vulkan ray-query Hydra delegate (`HoudiniRT v0.5.0`).**

---

## Which Tool Should I Install?

| Component | Best For | Key Capabilities | Release |
| :--- | :--- | :--- | :--- |
| **KarmaRT `v3.1.0`** (`extensions/karma_rt/`) | **Daily Solaris Lookdev with Full MaterialX & Karma Shaders** | `56×–60×` faster Karma XPU & `~20×` Karma CPU via session-only `LOP:Custom` overrides, **guaranteed MaterialX visibility (`Show Materials`)**, ADHD-ergonomic panel (`23` dark-UI SVGs), Auto-Turbo, Focus Crop, Res Scale, Lighting Diagnostics, H22 Bottleneck Advisor, **0 C++ build needed** | **[Download KarmaRT v3.1.0](https://github.com/JosephOIbrahim/Houdini_RT/releases/tag/v3.1.0)** · [Docs](extensions/karma_rt/README.md) · [Notes](docs/releases/v3.1.0.md) |
| **HoudiniRT `v0.5.0`** (`src/hdRT/`, `extensions/rt_toggle/`) | **Custom Vulkan Inline Ray-Query Path Tracer** | Progressive GPU Vulkan delegate (`hdRT.dll`) with bounded opaque OpenPBR, MaterialX `Image`/`st` textures, and importance-sampled latlong HDRI domes | **[Download v0.5.0 Preview](https://github.com/JosephOIbrahim/Houdini_RT/releases/tag/v0.5.0)** · [Install Guide](packaging/README.md) · [Notes](docs/releases/v0.5.0.md) |

> [!TIP]
> **Want materials to always render cleanly under RT?**
> Use **KarmaRT `v3.1.0`**. Its Hero `Enable RT` toggle enforces Houdini 22 `showMaterials(True)` + `showRenderPurpose(True)` + `Smooth` shading automatically, and pops up an amber **1-Click `Show Materials`** recovery bar whenever materials are suppressed.

---

## Solaris Realtime Ecosystem Architecture

```mermaid
flowchart LR
    classDef stage fill:#1e293b,stroke:#34d399,color:#ecfdf5,stroke-width:2px
    classDef prod fill:#164e39,stroke:#22c55e,color:#dcfce7,stroke-width:2px
    classDef krt fill:#15425c,stroke:#38bdf8,color:#e0f2fe,stroke-width:2px
    classDef hdrt fill:#2e1065,stroke:#a78bfa,color:#f3e8ff,stroke-width:2px

    STAGE["Solaris /stage LOP Network (Production USD + karmarendersettings)"]:::stage

    subgraph PROD ["Production Render Path (100% Untouched)"]
        NOOV["apply_viewport_overrides = False"]:::prod
        ROP["USD Render ROP / husk Disk Output (128 spp Full Parity)"]:::prod
        NOOV --> ROP
    end

    subgraph KARMART ["KarmaRT v3.1.0 Accelerator (Zero-Restart Session Layer)"]
        UI["ADHD-Ergonomic Panel / Shelf / Radial (23 SVGs)"]:::krt
        MATGUARD["Material & RenderPurpose Guard (showMaterials + Smooth)"]:::krt
        CUSTOM["Session-Only LOP:Custom (0 Recooks, Clean .hip Save)"]:::krt
        DELEGATES["Karma XPU (56x-60x) / Karma CPU (~20x) / Houdini VK"]:::krt
        UI --> MATGUARD --> CUSTOM --> DELEGATES
    end

    subgraph HDRT ["HoudiniRT v0.5.0 Native Vulkan Delegate"]
        PANEL["HoudiniRT Panel / RT Toggle"]:::hdrt
        VKDEL["hdRT.dll Hydra Render Delegate (Vulkan Ray Query + OpenPBR)"]:::hdrt
        PANEL --> VKDEL
    end

    STAGE --> NOOV
    STAGE --> CUSTOM
    STAGE --> VKDEL
```

---

## KarmaRT `v3.1.0` — 30-Second Lookdev Quick Start

```powershell
# 1. Unzip KarmaRT-v3.1.0-Houdini22.zip (or cd extensions/karma_rt)
# 2. Register the package, 23 SVG icons (HOUDINI_UI_ICON_PATH), and Karma XPU turbo env:
python tools/install_package.py --quarantine-legacy --xpu-turbo-env
```

1. Switch Houdini `22.0.*` (`22.0.429` & `22.0.504` verified) to the **Solaris** desktop and open **Karma RT**.
2. Click the green **`Enable RT · Karma XPU`** hero button (or switch live between `Karma XPU` and `Karma CPU`).
3. Leave your `/stage` graph untouched — `.hip` saves automatically strip session overrides and restore them right after save.

| RTX 4090 Mode (`22.0.504` `husk`) | Resolution / Samples | Pure Trace Time | Speedup |
| :--- | :--- | ---: | ---: |
| **Production Reference** | `1280×720`, `128` spp, Variance | ~11,480 ms | `1.0×` |
| **KarmaRT Live Draft + 50% Res Scale** | `640×360`, `9` spp, OptiX | **~203 ms** | **`56×` faster** |
| **KarmaRT Clay / Headlight AO** | `640×360`, `9` spp, `head_ao_samples=4` | **~190 ms** | **`60×` faster** |
| **Karma CPU (`Path Traced` + 50%)** | `640×360`, `9` spp | **~392 ms** | **`~20×` faster** |

See [extensions/karma_rt/README.md](extensions/karma_rt/README.md) for all 4 `v3.1.0` Mermaid diagrams (Artist Material Flow, 3-Layer Panel Map, Non-Destructive Sequence, and Zero-Churn FSM).

---

## HoudiniRT `v0.5.0` — Native Vulkan Ray-Query Delegate

`HoudiniRT` is a progressive GPU path tracer for Solaris (`v0.5.0` binary preview for Houdini `22.0.429` on Windows x64), implementing Vulkan inline ray queries (`hdRT.dll`) and bounded opaque OpenPBR with MaterialX `Image`/`st` textures and latlong HDRI domes.

### Artist Workflow

1. Author the scene in Solaris using Material Library, USD MaterialX Builder, OpenPBR Surface, and Assign Material.
2. Connect native `MtlX Image` nodes to supported inputs using `st` coordinates (`Texcoord`/`Geompropvalue` + optional `Place2D` / `USD Transform2D`).
3. Add a Dome Light with a latitude-longitude HDRI (native rotation, pole-axis, intensity, exposure, and color controls work live).
4. Open the **HoudiniRT** Python Panel, select your Scene Viewer, and click **On** (`Pause`/`Resume` and `Off` restore the prior renderer, pause state, and grid).
5. Click **Check scene support** for bounded stage inspection before rendering.

### Vulkan Delegate Architecture (`v0.5.0`)

```mermaid
flowchart LR
    classDef cpu fill:#15425c,stroke:#38bdf8,color:#e0f2fe,stroke-width:2px
    classDef gpu fill:#2e1065,stroke:#a78bfa,color:#f3e8ff,stroke-width:2px
    classDef out fill:#164e39,stroke:#22c55e,color:#dcfce7,stroke-width:2px

    subgraph CPU ["Hydra Sync & Execute (Main / CPU Threads)"]
        SYNC["Hydra Sync (Mesh, Material, Light, Camera Extraction)"]:::cpu
        IMG["Async CPU Image Decode & OCIO Conversion"]:::cpu
        REQ["Immutable Request Publication (Lock-Free, No Vulkan Wait)"]:::cpu
        SYNC --> REQ
        IMG --> REQ
    end

    subgraph GPU ["Dedicated Vulkan Render Thread"]
        UPLOAD["GPU Upload + Persistent Object BLAS / Instance TLAS"]:::gpu
        TRACE["Short-Batch Vulkan Ray-Query Path Tracing & Accumulation"]:::gpu
        RESOLVE["Resolve Kernel (Scene-Linear Beauty & Diagnostic AOVs)"]:::gpu
        GEN["Generation Check & Pause Batch Boundary"]:::gpu
        UPLOAD --> TRACE --> RESOLVE --> GEN
    end

    VIEW["Solaris SceneViewer Display"]:::out
    REQ --> UPLOAD
    GEN --> VIEW
```

<details>
<summary><strong>HoudiniRT v0.5.0 Reference Docs, Feature Scope & Build Toolchain</strong></summary>

- **Docs & Contracts:** [Artist controls](extensions/rt_toggle/README.md) · [Texture/HDRI design](docs/textures-hdri-design-2026-11-17.md) · [Native workflow evidence](docs/textures-hdri-native-workflow-2026-11-17.md) · [Verification & limits](docs/textures-hdri-verification-2026-11-17.md) · [Milestone history](claude-progress.md) · [Native build guide](src/hdRT/README.md#build)
- **Supported OpenPBR Inputs:** Base color, base weight, metalness, specular color, specular weight, roughness, and IOR (closest/bilinear level-zero filtering); uniform domes, up to 8 textured domes, distant lights, and rectangle/disk/uniformly scaled sphere lights.
- **Current Delegate Limits:** UDIMs, image sequences, mipmapping, normal maps, arbitrary shader graphs, extra OpenPBR lobes, material subsets, instancing, and subdivision remain unsupported (camera misses stay transparent; file changes in-place require `Off`/`On`).
- **Build & QA:** Tested on Windows 11, Houdini `22.0.429` HDK, VS 2022 Build Tools, CMake, Vulkan SDK `1.4`, and RTX 4090 with sealed exams in `verify/` and feature judges in `tests/textures_hdri/`.

</details>

---

## Repository Map

| Path | Purpose |
| :--- | :--- |
| [`extensions/karma_rt/`](extensions/karma_rt/README.md) | **KarmaRT `v3.1.0`** zero-restart Karma XPU/CPU Solaris lookdev accelerator |
| [`src/hdRT/`](src/hdRT/README.md) | Native Vulkan ray-query delegate (`hdRT.dll`), GPU kernels & capabilities |
| [`extensions/rt_toggle/`](extensions/rt_toggle/README.md) | Integrated HoudiniRT artist controls & stage support check |
| `tests/`, `verify/`, `specs/` | Reproducible probes, sealed human-owned exams, and contracts |
| `docs/`, `DECISIONS.md`, `claude-progress.md` | Release notes (`v3.1.0`, `v2.0.0`, `v0.5.0`), architecture logs & history |
| `third_party/` | Licensed reference implementations and test assets |

## License & Credits

HoudiniRT and its Python extensions use **Apache 2.0**. Pixar-derived files retain Tomorrow Open Source Technology License headers ([`src/hdRT/NOTICE.md`](src/hdRT/NOTICE.md)); vendored Adobe OpenPBR uses Apache 2.0, Sascha Willems Vulkan samples use MIT, and the `usd-wg` teapot asset is CC0. SideFX, Houdini, Solaris, Karma, and HDK are SideFX products; this project is independent and unaffiliated.
