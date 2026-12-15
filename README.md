# Video Decensored

简体中文 · [English](README.en.md)

## 简介

使用 Lada 对视频中的马赛克区域进行检测和时序修复。

**主要功能**

- 分别选择马赛克检测模型和画面修复模型
- 用 `max_clip_length` 限制单次处理的片段长度
- 可选用 FP16 半精度推理

<details>
<summary>常用参数的可选值</summary>

- [Video Decensor (Path Input)](#node-1) · `format`  
  `mp4` · `mkv` · `mov` · `webm` · `gif`

</details>

<a name="catalog"></a>

[查看全部 3 个节点及接线图](#ports)

## 示例

<details>
<summary>修复视频中的马赛克区域</summary>

相关节点　[Video Decensor (Path Input)](#node-1)

![修复视频中的马赛克区域](docs-cn/art/workflow.svg)

![Video Decensor (Path Input) 接线图](docs-cn/art/node-001.svg)

</details>

## ComfyUI 工作流

在画布上添加 [Video Decensor (Path Input)](#node-1)。

从本地视频读取连续画面，用修复模型检测并处理马赛克区域。先选一段包含运动的短片，逐帧检查修复区域的边缘和时序连续性。

<a name="install"></a>

## 安装

先安装 [ComfyUI](https://github.com/Comfy-Org/ComfyUI) 和 `comfy-cli`，将 CLI 指向提供此版本的 Registry。

```bash
comfy node install comfyui-video-decensored-offline@1.0.3 --mode local --no-deps --exit-on-fail
```

`--no-deps` 会跳过依赖安装，运行时使用镜像和包中已有的依赖。重启 ComfyUI 后，双击画布搜索 `Video Decensor (Path Input)`。

参考环境为 Linux x86_64、Python 3.12 和 ComfyUI 0.48.1。

<a name="ports"></a>

## 参数与接线图

<a name="node-1"></a>

<details>
<summary>Video Decensor (Path Input)</summary>

工作流标识 `LadaVideoDecensorPath`　·　菜单 `Video Restoration`

![Video Decensor (Path Input) · 接线图](docs-cn/art/node-001.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `video_path` | `STRING` | 接线输入 |
| 必填 | `detection_model` | `COMBO` | 下拉选项 |
| 必填 | `restoration_model` | `COMBO` | 下拉选项 |
| 必填 | `device` | `COMBO` | `Auto` / `cuda` / `mps` / `cpu` |
| 必填 | `max_clip_length` | `INT` | 20 ～ 500 |
| 必填 | `detect_face_mosaics` | `BOOLEAN` | 布尔值 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `encoding_preset` | `COMBO` | 下拉选项 |
| 必填 | `encoder` | `COMBO` | 下拉选项 |
| 必填 | `encoder_options` | `STRING` | 文本 |
| 必填 | `filename_prefix` | `STRING` | 文本 |
| 必填 | `format` | `COMBO` | `mp4` / `mkv` / `mov` / `webm` / `gif` |
| 输出 1 | `video_path` | `STRING` | 文本 |

可作为工作流执行终点。

</details>

<a name="node-2"></a>

<details>
<summary>Video Decensor (Upload)</summary>

工作流标识 `LadaVideoDecensor`　·　菜单 `Video Restoration`

![Video Decensor (Upload) · 接线图](docs-cn/art/node-002.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `video_path` | `COMBO` | 下拉选项 |
| 必填 | `detection_model` | `COMBO` | 下拉选项 |
| 必填 | `restoration_model` | `COMBO` | 下拉选项 |
| 必填 | `device` | `COMBO` | `Auto` / `cuda` / `mps` / `cpu` |
| 必填 | `max_clip_length` | `INT` | 20 ～ 500 |
| 必填 | `detect_face_mosaics` | `BOOLEAN` | 布尔值 |
| 必填 | `fp16` | `BOOLEAN` | 布尔值 |
| 必填 | `encoding_preset` | `COMBO` | 下拉选项 |
| 必填 | `encoder` | `COMBO` | 下拉选项 |
| 必填 | `encoder_options` | `STRING` | 文本 |
| 必填 | `filename_prefix` | `STRING` | 文本 |
| 必填 | `format` | `COMBO` | `mp4` / `mkv` / `mov` / `webm` / `gif` |
| 输出 1 | `video_path` | `STRING` | 文本 |

可作为工作流执行终点。

</details>

<a name="node-3"></a>

<details>
<summary>Video Downloader from URL</summary>

工作流标识 `LadaVideoDownloader`　·　菜单 `Video Restoration`

![Video Downloader from URL · 接线图](docs-cn/art/node-003.svg)

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `url` | `STRING` | 文本 |
| 必填 | `filename` | `STRING` | 文本 |
| 必填 | `overwrite` | `BOOLEAN` | 布尔值 |
| 输出 1 | `video_path` | `STRING` | 文本 |

</details>

---

[打包说明](PACKAGING.md)

<a name="original"></a>

<details>
<summary>展开查看原有文档、来源与版本说明</summary>

# comfyui-video-decensored-offline

Offline-ready, memory-guarded ComfyUI custom node pack (`comfyui-video-decensored`) prepared for air-gapped deployments and memory-bounded containers.

## Offline & Stability Hardening

- **Preflight RAM/VRAM OOM protection (`_offline_memory.py`)**: Guards large (`>= 64 MiB`) tensor allocations, concatenations, upscales, and batch repeats (`0` call sites) via ComfyUI `comfy.memory_management.check_cpu_allocation` (with cgroup v2/v1 fallback) and GPU free VRAM checks.
- **Zero startup/runtime pip installs**: Removed `install.py` / `requirements.txt` (`dependencies = []` in `pyproject.toml`) and neutralized `0` runtime pip call(s).
- **Offline-first model loading**: Enforced `local_files_only=True` on `0` HuggingFace loader/download call(s) (overridable via `COMFYUI_OFFLINE_ALLOW_DOWNLOAD=1`).
- **CPU-only & headless safety**: Guarded `7` `torch.cuda.empty_cache()` call(s) and `0` top-level `PromptServer.instance` reference(s).
- **Public sanitization**: 公开化元数据脱敏.
- **Built-in offline fallbacks**: none required.


</details>
