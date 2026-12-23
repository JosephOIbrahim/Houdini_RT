<p>
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/logo/logo-dark.svg">
    <img src="assets/logo/logo-light.svg" alt="Houdini_RT" width="400">
  </picture>
</p>

# A fast preview mode for Karma in Houdini 22.

KarmaRT speeds up your Solaris viewport while you light and shade, and leaves your final render settings alone.

<br>

<a href="https://github.com/JosephOIbrahim/Houdini_RT/releases/download/v3.1.0/KarmaRT-v3.1.0-Houdini22.zip"><img src="assets/readme/download-karmart.svg" alt="Download KarmaRT" height="64"></a>

<sub>v3.1.0 · Houdini 22.0 on Windows · Checked in 22.0.429 and 22.0.504<br>No compiling. The installer needs Python 3 on your PATH.</sub>

<br>

> [!WARNING]
> **Installing KarmaRT switches HoudiniRT off,** if you have it. HoudiniRT is the other tool in this repo, a preview renderer. Nothing is deleted, and you can [keep it on](#01-install-karmart).

<br>

| Go to | When you want to |
|:---|:---|
| **[01 Install KarmaRT](#01-install-karmart)** | Get from download to a fast viewport |
| **[02 Use KarmaRT](#02-use-karmart)** | Pick a preset, or see how fast it is |
| **[03 Try HoudiniRT](#03-try-houdinirt)** | Test the separate Vulkan path tracer |
| **[04 When you get stuck](#04-when-you-get-stuck)** | Fix something that isn't working |
| **[05 Reference](#05-reference)** | Read the limits, releases, code map and license |

<img src="assets/readme/section-1.svg" alt="Section 1 of 5" width="100%" height="80">

## 01 Install KarmaRT

**1. Download and unzip**

Get [KarmaRT v3.1.0](https://github.com/JosephOIbrahim/Houdini_RT/releases/download/v3.1.0/KarmaRT-v3.1.0-Houdini22.zip). Unzip it somewhere permanent, because Houdini loads it from that folder.

<br>

**2. Run the installer**

Close Houdini. Open PowerShell in the unzipped `KarmaRT` folder and run:

```powershell
python tools/install_package.py --quarantine-legacy --xpu-turbo-env
```

To keep HoudiniRT on, leave out `--quarantine-legacy`.

<br>

**3. Turn it on**

Open Houdini and switch to the **Solaris** desktop. Open **Karma RT** from its shelf, or from **New Pane Tab Type**.

Click **Enable RT · Karma XPU**.

<br>

<details>
<summary><strong>What the installer changes, and how to undo it</strong></summary>

<br>

It writes one file, `karma_rt.json`, to your Houdini packages folder. The default is `Documents/houdini22.0/packages`, unless `HOUDINI_USER_PREF_DIR` is set.

| Flag | What it does |
|:---|:---|
| `--dry-run` | Shows the changes without making them |
| `--quarantine-legacy` | Adds `.disabled-before-karmart` to the names of the HoudiniRT package files |
| `--xpu-turbo-env` | Sets two Karma XPU performance variables for Houdini |
| `--gpu-only` | Keeps Karma XPU on OptiX GPUs |
| `--max-tex-res 2048` | Caps shader texture size |
| `--packages-dir "<folder>"` | Installs to another packages folder |
| `--uninstall` | Removes `karma_rt.json` |

Uninstalling does not switch HoudiniRT back on. To do that, close Houdini, remove the `.disabled-before-karmart` ending yourself, then restart.

If a file with that ending already exists, the installer skips that package and HoudiniRT stays on. Look for `skipped_quarantine_target_exists` in its output, then move the old file elsewhere and run it again.

**From source:** the same installer is in [`extensions/karma_rt`](extensions/karma_rt/README.md).

</details>

<img src="assets/readme/section-2.svg" alt="Section 2 of 5" width="100%" height="80">

## 02 Use KarmaRT

**Preview settings last for the session. They stay out of your saved scene.**

```mermaid
flowchart TD
    accTitle: How KarmaRT keeps previews out of your scene file
    accDescr: You click Enable RT. KarmaRT speeds up the viewport with settings for this session. When you save, KarmaRT takes those settings out first, so the scene file is clean.
    U["You click<br/>Enable RT"] --> V["Viewport<br/>speeds up"]
    V --> S["You save"]
    S --> R["Preview settings<br/>removed"]
    R --> C["Clean<br/>.hip file"]
    classDef default fill:#CFCFCF,stroke:#0A0A0A,stroke-width:1.5px,color:#0A0A0A
    classDef software fill:#FF7759,stroke:#0A0A0A,stroke-width:2.5px,color:#0A0A0A
    class V,R software
    linkStyle default stroke:#808080,stroke-width:2px
```

<sub>Orange is KarmaRT. Gray is you. Your preview comes back right after the save.</sub>

<br>

### Pick a preset

| Preset | Use it to |
|:---|:---|
| **Live Draft** | Move fast, at 9 samples |
| **Lookdev** | Judge materials and light, at 36 samples |
| **Final Parity** | Clear the preview settings and match your disk render |
| **Vulkan** | Lay out a shot in Houdini's own Vulkan viewport |
| **Clay / Headlight AO** | Check shapes, with materials hidden |

To use Karma CPU instead of XPU, change **Engine** in the panel. **Restore Scene** puts the viewport back the way it was.

<br>

### How fast it is

**Live Draft at half resolution took about 203 ms. The full-quality reference took about 11,480 ms.** That is 56× faster, and it is a smaller, rougher image.

<details>
<summary><strong>See every measurement</strong></summary>

<br>

One RTX 4090, Houdini 22.0.504, trace time only, measured with `husk`.

| Mode | Size | Samples | Time | Speedup |
|:---|:---|---:|---:|:---|
| Production reference | 1280×720 | 128 | ~11,480 ms | 1× |
| Live Draft, 50% scale | 640×360 | 9 | ~203 ms | 56× |
| Clay / Headlight AO | 640×360 | 9 | ~190 ms | 60× |
| Karma CPU, Path Traced, 50% scale | 640×360 | 9 | ~392 ms | ~20×, against Karma CPU in Variance mode |

</details>

**[See every control](extensions/karma_rt/README.md)**, including focus crop, resolution scale, lighting checks and the scene advisor.

<img src="assets/readme/section-3.svg" alt="Section 3 of 5" width="100%" height="80">

## 03 Try HoudiniRT

HoudiniRT is a second, separate tool. It is a new GPU renderer for Solaris, built on Vulkan ray queries.

**Use KarmaRT for daily work.** Try HoudiniRT if you want to test the renderer itself.

<br>

**1. Install the preview**

Get [HoudiniRT v0.5.0](https://github.com/JosephOIbrahim/Houdini_RT/releases/tag/v0.5.0) and follow the [install guide](packaging/README.md). It covers the checksum, rollback and uninstall.

<sub>Windows x64 · Houdini 22.0.429 only · Vulkan 1.2 GPU with ray queries · Tested on one RTX 4090</sub>

<br>

**2. Check your scene**

Open **New Pane Tab Type**, then **HoudiniRT**. Choose your Solaris viewer and click **Check scene support**. It lists what this preview doesn't support.

<br>

**3. Render**

Click **Render with HoudiniRT**.

<br>

<details>
<summary><strong>What it can and can't render</strong></summary>

<br>

**It can render** opaque OpenPBR materials with MaterialX image textures. It supports HDRI domes and distant, rectangle, disk and sphere lights.

**It can't render** UDIMs, image sequences, mipmaps, normal maps, arbitrary shader graphs, extra OpenPBR lobes, material subsets, instancing or subdivision.

- The camera background stays transparent.
- If you change an image file on disk, turn HoudiniRT off and on to reload it.

[Full scope and design](docs/how-it-works.md#houdinirt)

</details>

<img src="assets/readme/section-4.svg" alt="Section 4 of 5" width="100%" height="80">

## 04 When you get stuck

| What you see | Try this first |
|:---|:---|
| **Gray or clay materials** | Click **Show Materials** in the amber bar |
| **No Karma RT shelf or panel** | Your Documents folder may have moved. Run the installer again with `--packages-dir` |
| **A viewport stuck in preview** | Click **Restore Scene**, then **Emergency Reset** if that fails |
| **HoudiniRT is gone** | The KarmaRT installer [switched it off](#01-install-karmart) |
| **HoudiniRT won't load** | Check that you are in Houdini 22.0.429 |
| **HoudiniRT is slow to start** | Wait. One first start took about 32 seconds |

To find your packages folder, run `hou.homeHoudiniDirectory()` in Houdini's Python Shell. It is the `packages` folder inside that path.

**[Report a bug](https://github.com/JosephOIbrahim/Houdini_RT/issues)**

<img src="assets/readme/section-5.svg" alt="Section 5 of 5" width="100%" height="80">

## 05 Reference

| Page | What it holds |
|:---|:---|
| **[KarmaRT guide](extensions/karma_rt/README.md)** | Every preset, control and test |
| **[HoudiniRT controls](extensions/rt_toggle/README.md)** | The panel, scene check and light support |
| **[How it works](docs/how-it-works.md)** | Both designs, limits and evidence |
| **[Release notes](https://github.com/JosephOIbrahim/Houdini_RT/releases)** | [v3.1.0](docs/releases/v3.1.0.md), [v2.0.0](docs/releases/v2.0.0.md) and [v0.5.0](docs/releases/v0.5.0.md) |
| **[Build HoudiniRT](src/hdRT/README.md#build)** | Compile the renderer from source |

<details>
<summary><strong>Where things live in this repo</strong></summary>

<br>

| Path | What it holds |
|:---|:---|
| [`extensions/karma_rt/`](extensions/karma_rt/README.md) | KarmaRT |
| [`src/hdRT/`](src/hdRT/README.md) | The HoudiniRT renderer |
| [`extensions/rt_toggle/`](extensions/rt_toggle/README.md) | The HoudiniRT panel and scene check |
| `tests/`, `verify/`, `specs/` | Tests, sealed exams and build contracts |
| `docs/`, [`DECISIONS.md`](DECISIONS.md), [`claude-progress.md`](claude-progress.md) | Release notes, design records and history |
| `third_party/` | Licensed reference code and test assets |

</details>

<br>

### License

[Apache 2.0](LICENSE). This project is independent of SideFX. Houdini, Solaris, Karma and HDK are SideFX products.

<details>
<summary><strong>Third-party code and credits</strong></summary>

<br>

| Source | License |
|:---|:---|
| Pixar OpenUSD files | Tomorrow Open Source Technology License. Headers are kept, and [NOTICE](src/hdRT/NOTICE.md) lists each file |
| Adobe OpenPBR | Apache 2.0 |
| Sascha Willems Vulkan samples | MIT |
| `usd-wg` teapot | CC0 |

</details>
