# How it works

[Back to the README](../README.md) · [KarmaRT guide](../extensions/karma_rt/README.md) · [HoudiniRT controls](../extensions/rt_toggle/README.md)

This repo holds two separate tools. KarmaRT speeds up the Karma you already have. HoudiniRT is a new renderer.

In the diagrams, orange is what the software does. Gray is your side.

## KarmaRT

**KarmaRT changes the viewport and leaves the disk render alone.** Both read the same Solaris stage.

```mermaid
flowchart TD
    accTitle: The viewport and the disk render take separate paths
    accDescr: Your Solaris stage feeds two paths. KarmaRT makes materials visible and adds session settings, which gives a fast viewport. The disk render reads the stage without those settings.
    S["Your Solaris<br/>stage"] --> M["Materials<br/>made visible"]
    M --> O["Session settings<br/>added"]
    O --> V["Fast viewport"]
    S --> D["Disk render,<br/>your settings"]
    classDef default fill:#CFCFCF,stroke:#0A0A0A,stroke-width:1.5px,color:#0A0A0A
    classDef software fill:#FF7759,stroke:#0A0A0A,stroke-width:2.5px,color:#0A0A0A
    class M,O,V software
    linkStyle default stroke:#808080,stroke-width:2px
```

- The session settings live on Houdini's `LOP:Custom` layer. KarmaRT adds no LOP nodes and causes no recooks.
- The disk path is a USD Render ROP or `husk`. It reads the stage with `apply_viewport_overrides = False`.
- Turning RT on sets `showMaterials(True)`, `showRenderPurpose(True)` and `Smooth` shading.
- The viewport can use Karma XPU, Karma CPU or Houdini VK.

The [KarmaRT guide](../extensions/karma_rt/README.md) has the full panel map, save sequence and session states.

## HoudiniRT

**HoudiniRT keeps scene reading and GPU work on separate threads,** so an ordinary scene edit does not wait for the renderer. Resizing or removing a render buffer does wait, until the render thread is idle.

```mermaid
flowchart TD
    accTitle: How a scene edit becomes a HoudiniRT image
    accDescr: Your scene edit is read on the CPU, then published as a fixed request. A separate render thread uploads it, traces it in short batches and resolves an image. The image appears in your viewer.
    E["You edit<br/>the scene"] --> S["Scene read<br/>on CPU"]
    S --> Q["Request<br/>published"]
    Q --> T["GPU traces<br/>short batches"]
    T --> R["Image<br/>resolved"]
    R --> V["You see it in<br/>the viewer"]
    classDef default fill:#CFCFCF,stroke:#0A0A0A,stroke-width:1.5px,color:#0A0A0A
    classDef software fill:#FF7759,stroke:#0A0A0A,stroke-width:2.5px,color:#0A0A0A
    class S,Q,T,R software
    linkStyle default stroke:#808080,stroke-width:2px
```

- **Scene read:** Hydra sync extracts meshes, materials, lights and the camera. Images decode on the CPU with OCIO conversion.
- **Request published:** each request is immutable. A short mutex guards the handoff, with no wait on Vulkan.
- **GPU traces:** the render thread uploads the scene, keeps object BLAS and instance TLAS structures, then traces with Vulkan ray queries.
- **Image resolved:** the resolve step writes scene-linear beauty and diagnostic AOVs. Pause takes effect between batches.

### What v0.5.0 supports

- **OpenPBR inputs:** base color, base weight, metalness, specular color, specular weight, roughness and IOR.
- **Textures:** MaterialX `Image` nodes on `st` coordinates, with closest or bilinear filtering at level zero.
- **Coordinates:** `Texcoord` or `Geompropvalue`, with optional `Place2D` or `USD Transform2D`.
- **Lights:** uniform domes, up to eight textured domes, distant lights, rectangle and disk lights, and uniformly scaled sphere lights.
- **Dome controls:** rotation, pole axis, intensity, exposure and color update live.

### What it does not support

- UDIMs, image sequences, mipmapping, normal maps and arbitrary shader graphs.
- Extra OpenPBR lobes, material subsets, instancing and subdivision.
- A visible HDRI background. Camera misses stay transparent.
- Live reload of an image file changed on disk. Turn HoudiniRT off and on.

### A first scene

1. Build materials with Material Library, USD MaterialX Builder, OpenPBR Surface and Assign Material.
2. Connect `MtlX Image` nodes to the supported inputs.
3. Add a Dome Light with a latitude-longitude HDRI.
4. Open the **HoudiniRT** panel, choose your viewer and click **Check scene support**.
5. Click **Render with HoudiniRT**. **Pause / Resume** controls that viewer.
6. Click **Turn off — restore previous renderer** to go back. It restores the earlier renderer, pause state and grid.

### Evidence and build

Tested on Windows 11 with the Houdini 22.0.429 HDK, VS 2022 Build Tools, CMake, Vulkan SDK 1.4 and an RTX 4090. The sealed exams are in `verify/`, and the feature judges are in `tests/textures_hdri/`.

| Page | What it holds |
|:---|:---|
| [Texture and HDRI design](textures-hdri-design-2026-11-17.md) | The contract for v0.5.0 |
| [Native workflow evidence](textures-hdri-native-workflow-2026-11-17.md) | The recorded Houdini runs |
| [Verification and limits](textures-hdri-verification-2026-11-17.md) | What was measured, and what was not |
| [Milestone history](../claude-progress.md) | Each step so far |
| [Build guide](../src/hdRT/README.md#build) | Compile the renderer |
