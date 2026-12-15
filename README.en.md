# Video Decensored

[简体中文](README.md) · English

## About

Detect and restore pixelated regions across video frames with Lada. Supply a local file path or use the separate URL loader.

**Features**

- Separate models for mosaic detection and video restoration
- Clip length limit with `max_clip_length`
- Optional FP16 inference

<details>
<summary>Supported options for common parameters</summary>

- [Video Decensor (Path Input)](#node-1) · `format`  
  `mp4` · `mkv` · `mov` · `webm` · `gif`

</details>

<a name="catalog"></a>

[Browse all 3 nodes and wiring diagrams](#ports)

## Examples

<details>
<summary>Restore pixelated regions in a video</summary>

Nodes · [Video Decensor (Path Input)](#node-1)

![Restore pixelated regions in a video (Chinese diagram)](docs-cn/art/workflow.svg)

![Video Decensor (Path Input) wiring diagram](docs-cn/art/node-001.svg)

</details>

## ComfyUI workflow

Start with [Video Decensor (Path Input)](#node-1).

1. Choose a local video file.
2. Select a restoration model.
3. Detect and restore pixelated regions.
4. Check consistency across adjacent frames.

<a name="install"></a>

## Installation

Install [ComfyUI](https://github.com/Comfy-Org/ComfyUI) and `comfy-cli`, then configure the CLI to use the registry that hosts this version.

```bash
comfy node install comfyui-video-decensored-offline@1.0.3 --mode local --no-deps --exit-on-fail
```

`--no-deps` skips dependency installation. The package uses the libraries in the image and the bundle. Restart ComfyUI, double-click the canvas and search for `Video Decensor (Path Input)`.

Reference environment · Linux x86_64 · Python 3.12 · ComfyUI 0.48.1

<a name="ports"></a>

## Parameters and wiring

<a name="node-1"></a>

<details>
<summary>Video Decensor (Path Input)</summary>

Workflow ID `LadaVideoDecensorPath` · Menu `Video Restoration`

![Video Decensor (Path Input) · wiring diagram](docs-cn/art/node-001.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `video_path` | `STRING` | Connected input |
| Required | `detection_model` | `COMBO` | Dropdown |
| Required | `restoration_model` | `COMBO` | Dropdown |
| Required | `device` | `COMBO` | `Auto` / `cuda` / `mps` / `cpu` |
| Required | `max_clip_length` | `INT` | 20 to 500 |
| Required | `detect_face_mosaics` | `BOOLEAN` | Boolean |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `encoding_preset` | `COMBO` | Dropdown |
| Required | `encoder` | `COMBO` | Dropdown |
| Required | `encoder_options` | `STRING` | Text |
| Required | `filename_prefix` | `STRING` | Text |
| Required | `format` | `COMBO` | `mp4` / `mkv` / `mov` / `webm` / `gif` |
| Output 1 | `video_path` | `STRING` | Text |

This node can serve as a workflow output.

</details>

<a name="node-2"></a>

<details>
<summary>Video Decensor (Upload)</summary>

Workflow ID `LadaVideoDecensor` · Menu `Video Restoration`

![Video Decensor (Upload) · wiring diagram](docs-cn/art/node-002.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `video_path` | `COMBO` | Dropdown |
| Required | `detection_model` | `COMBO` | Dropdown |
| Required | `restoration_model` | `COMBO` | Dropdown |
| Required | `device` | `COMBO` | `Auto` / `cuda` / `mps` / `cpu` |
| Required | `max_clip_length` | `INT` | 20 to 500 |
| Required | `detect_face_mosaics` | `BOOLEAN` | Boolean |
| Required | `fp16` | `BOOLEAN` | Boolean |
| Required | `encoding_preset` | `COMBO` | Dropdown |
| Required | `encoder` | `COMBO` | Dropdown |
| Required | `encoder_options` | `STRING` | Text |
| Required | `filename_prefix` | `STRING` | Text |
| Required | `format` | `COMBO` | `mp4` / `mkv` / `mov` / `webm` / `gif` |
| Output 1 | `video_path` | `STRING` | Text |

This node can serve as a workflow output.

</details>

<a name="node-3"></a>

<details>
<summary>Video Downloader from URL</summary>

Workflow ID `LadaVideoDownloader` · Menu `Video Restoration`

![Video Downloader from URL · wiring diagram](docs-cn/art/node-003.svg)

| Direction | Port or parameter | Type | Values or description |
|:---|:---|:---|:---|
| Required | `url` | `STRING` | Text |
| Required | `filename` | `STRING` | Text |
| Required | `overwrite` | `BOOLEAN` | Boolean |
| Output 1 | `video_path` | `STRING` | Text |

</details>

---

[Packaging](PACKAGING.md) · [Original documentation](README.md#original)
