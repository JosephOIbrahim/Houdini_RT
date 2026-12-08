<picture>
  <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
  <img src="assets/logo/logo-light.svg" alt="HoudiniRT" width="360">
</picture>

# HoudiniRT for Houdini 22

> **New — KarmaRT v3.1.0 (Zero-Restart Karma XPU / CPU Solaris Accelerator):**
> **[Download KarmaRT v3.1.0](https://github.com/JosephOIbrahim/Houdini_RT/releases/tag/v3.1.0)** for Windows x64 / Houdini `22.0.*` (`22.0.429` & `22.0.504` verified). Accelerates native Karma XPU up to **56×–60×** (and Karma CPU **~20×**) via non-destructive session-only `LOP:Custom` overrides with guaranteed Karma XPU/CPU material visibility & 1-click **Show Materials**, an ADHD-ergonomic Hero toggle & progressive-disclosure UI, 23 bundled dark-UI SVG icons, live GPU/VRAM/OptiX HUD telemetry, Lookdev lighting diagnostics, Auto-Turbo, Stage boosters, and an H22 Scene Bottleneck Advisor.
> - [KarmaRT v3.1.0 Documentation & Quick Start](extensions/karma_rt/README.md)
> - [KarmaRT v3.1.0 Release Notes](docs/releases/v3.1.0.md)

### Solaris Realtime Ecosystem Overview

```mermaid
flowchart LR
    STAGE["Solaris /stage LOP Network (Production USD + karmarendersettings)"]

    subgraph PROD ["Production Render Path (100% Untouched)"]
        NOOV["apply_viewport_overrides = False"]
        ROP["USD Render ROP / husk Disk Output (128 spp Full Parity)"]
        NOOV --> ROP
    end

    subgraph KARMART ["KarmaRT v3.1 Accelerator (Zero-Restart Session Layer)"]
        UI["ADHD-Ergonomic PySide6 Panel / Shelf / Radial (23 SVGs)"]
        GUARD["UsdRenderers.json Zero-Restart Guard + Double-Denoise Check"]
        CUSTOM["Session-Only LOP:Custom (Provenance Stamped, 0 Recooks)"]
        DELEGATES["Karma XPU (56x-60x) / Karma CPU (~20x) / Houdini VK"]
        UI --> GUARD --> CUSTOM --> DELEGATES
    end

    subgraph HDRT ["HoudiniRT Native Vulkan Delegate (v0.5.0)"]
        PANEL["HoudiniRT Panel / RT Toggle"]
        VKDEL["hdRT.dll Hydra Render Delegate (Vulkan Ray Query + OpenPBR)"]
        PANEL --> VKDEL
    end

    STAGE --> NOOV
    STAGE --> CUSTOM
    STAGE --> VKDEL
```

HoudiniRT also includes a progressive GPU path tracer for Solaris, implemented as a Hydra
render delegate with Vulkan inline ray queries and Adobe OpenPBR. Native Houdini
nodes author the scene; the integrated HoudiniRT panel controls the chosen viewer.

**[Download the v0.5.0 preview](https://github.com/JosephOIbrahim/Houdini_RT/releases/tag/v0.5.0)**
for Windows x64 / Houdini 22.0.429. The binary bundle includes renderer and artist
controls together. Follow the [integrated installation guide](packaging/README.md)
and [release notes](docs/releases/v0.5.0.md); source archives require compilation.

## Current delivery: UVs, textures and HDRI lighting

The Phase 4B delivery adds native MaterialX Image and UV inputs, PNG/JPEG/EXR/HDR
loading, current-config OCIO conversion, and importance-sampled latlong Dome Lights.
It builds on live scene edits, GPU accumulation/resolve, finite lights, authored
normals, diagnostic outputs and bounded opaque OpenPBR materials.

- [Artist controls and supported inputs](extensions/rt_toggle/README.md)
- [Current texture/HDRI contract](docs/textures-hdri-design-2026-11-17.md)
- [Native Houdini node and reference evidence](docs/textures-hdri-native-workflow-2026-11-17.md)
- [Verification, installation and known limits](docs/textures-hdri-verification-2026-11-17.md)
- [Milestone history](claude-progress.md)

The dated contract and capability profile describe the current release. Earlier
Phase 4A prose in the native developer README describes the previous milestone;
its later native-workflow section and the links above cover this delivery.

## Artist workflow

1. Author the scene in Solaris. Use Material Library, a USD MaterialX Builder,
   OpenPBR Surface and Assign Material for supported opaque materials.
2. Connect native MtlX Image nodes to supported color or scalar inputs. Use `st`
   coordinates through Texcoord/Geompropvalue and optional Place2D/USD Transform2D.
3. Add a Dome Light with a latitude-longitude HDRI; use its native rotation,
   pole-axis, intensity, exposure and color controls.
4. Open the HoudiniRT Python Panel, choose the intended Scene Viewer and enable
   rendering. Pause/Resume and Off operate on that viewer. Off restores its prior
   renderer, pause state and reference-grid visibility.
5. Use Check scene support for bounded stage inspection. Asset availability and
   decoding remain unassessed there; native renderer diagnostics report failures.

The panel, shelf, radial menu and optional node share one session controller.
Material and light controls remain native Houdini controls. No model connection
or separate Python sidecar is required to render.

## Architecture

```mermaid
flowchart LR
    subgraph CPU ["Hydra Sync & Execute (Main / CPU Threads)"]
        SYNC["Hydra Sync (Mesh, Material, Light, Camera Extraction)"]
        IMG["Async CPU Image Decode & OCIO Conversion"]
        REQ["Immutable Request Publication (Lock-Free, No Vulkan Wait)"]
        SYNC --> REQ
        IMG --> REQ
    end

    subgraph GPU ["Dedicated Vulkan Render Thread"]
        UPLOAD["GPU Upload + Persistent Object BLAS / Instance TLAS"]
        TRACE["Short-Batch Vulkan Ray-Query Path Tracing & Accumulation"]
        RESOLVE["Resolve Kernel (Scene-Linear Beauty & Diagnostic AOVs)"]
        GEN["Generation Check & Pause Batch Boundary"]
        UPLOAD --> TRACE --> RESOLVE --> GEN
    end

    VIEW["Solaris SceneViewer Display"]
    REQ --> UPLOAD
    GEN --> VIEW
```

Hydra Sync extracts CPU scene data. Execute publishes immutable requests without
Vulkan calls or waiting for the render thread. Object-space mesh resources and
BLASes persist; transforms/visibility update instances, and shading changes update
independent material, UV and image resources. CPU image decoding runs asynchronously.

The render thread owns GPU uploads, acceleration structures and tracing. Short
batches accumulate samples in device-local memory; a separate resolve kernel
produces scene-linear images. Generation checks prevent stale publication.
Pause is acknowledged at a completed batch boundary; paused edits resume with the
latest scene. Actual counters record submitted work and resource updates.

## Build and validation

The tested toolchain is Windows 11, Houdini 22.0.429/HDK, Visual Studio 2022 Build
Tools, CMake, Vulkan SDK 1.4 and an RTX 4090. Use the matching Houdini SDK and
its OpenUSD, OpenImageIO and OpenColorIO libraries. See
[the native build instructions](src/hdRT/README.md#build).

Sealed exams in `verify/` remain unmodified regression gates. Additional feature
probes and separate judges in `tests/textures_hdri/` cover native translation,
image decoding/color handling, sampling, lighting transport and installed GUI
behavior. Receipts bind sources, executable inputs, exact assets and outputs.
Vulkan validation must remain silent through teardown. The verification report
separates physical references from live-vs-fresh scene update comparisons.

## Bounded feature scope

Supported images feed seven opaque isotropic OpenPBR inputs: base color, base
weight, metalness, specular color, specular weight, roughness and IOR. Closest and
bilinear filters operate at level zero. Uniform domes, up to eight textured domes,
distant lights and rectangle/disk/uniformly-scaled sphere lights are supported.
Beauty and geometric diagnostic outputs share a publication generation.

UDIMs, sequences, mipmapping, normal maps, arbitrary shader graphs, additional
OpenPBR lobes, material subsets, instancing and subdivision remain unsupported.
HDRIs illuminate and reflect; camera misses remain transparent. External changes
to the same image file require Off/On for explicit reload. Limits and fallback
rules are specified in the current contract and `src/hdRT/capabilities.json`.

## Repository

| Path | Purpose |
| --- | --- |
| `extensions/karma_rt/` | KarmaRT v3.1.0 zero-restart Karma XPU/CPU Solaris lookdev accelerator |
| `src/hdRT/` | Native delegate, GPU kernels and capability profile |
| `extensions/rt_toggle/` | Integrated HoudiniRT artist controls and stage inspection |
| `tests/` | Reproducible feature probes and independent judges |
| `verify/`, `specs/` | Human-owned sealed exams and original specifications |
| `src/furnace/` | Standalone foundational GPU experiments |
| `docs/` | Dated designs, reference evidence and verification reports |
| `DECISIONS.md`, `claude-progress.md` | Lessons and implementation history |
| `third_party/` | Licensed reference implementations and test assets |

## License and credits

HoudiniRT and its Python extension use Apache 2.0. Pixar-derived files retain
Tomorrow Open Source Technology License headers; see `src/hdRT/NOTICE.md`.
Vendored Adobe OpenPBR uses Apache 2.0, Sascha Willems Vulkan samples use MIT,
and the usd-wg teapot asset is CC0. Third-party directories retain their licenses.
The external CPython runtime is not part of this repository.

Houdini, Solaris, Karma and the HDK are SideFX products. This project is independent
and is not affiliated with or endorsed by SideFX. Karma is a reference renderer
for the explicitly shared subset of the verification scenes.
