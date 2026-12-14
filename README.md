# video decensored

使用 Lada 对视频中的马赛克区域进行检测和时序修复。支持上传文件或传入本地路径，也提供单独的 URL 下载入口。

[节点索引](#catalog)　·　[打包说明](PACKAGING.md)　·　[原版说明](#original)

## 使用示例

```mermaid
flowchart LR
    A["指定本地视频路径"] --> B["选择修复模型"] --> C["检测并修复马赛克"] --> D["检查相邻帧连续性"]
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style B fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style C fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style D fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

## 安装与定位

接口参考版本 **1.0.3**　·　**3** 个节点　·　部署基线 **Linux x86_64 / Python 3.12 / ComfyUI 0.48.1**

在已配置对应 Registry 的 ComfyUI 环境中，使用以下命令安装指定版本。`--no-deps` 会跳过依赖安装，运行时使用镜像和包内提供的依赖。

```bash
comfy node install comfyui-video-decensored-offline@1.0.3 --mode local --no-deps --exit-on-fail
```

重启 ComfyUI 后，在画布上双击并搜索 **Video Decensor (Path Input)**。导入 API 工作流时，用下表中的 `class_type` 核对节点标识。

<a name="catalog"></a>

## 节点索引

点击节点名查看接线图。蓝色表示必填项，橙色表示可选项，绿色表示输出。`COMBO` 表示下拉选择。端口较多时，图中每组展示前四项，完整顺序见图下方的表格。

| 节点接线图 | 工作流 class_type | 必填 / 可选 | 输出类型 |
|:---|:---|---:|:---|
| [Video Decensor (Path Input)](#node-1) | `LadaVideoDecensorPath` | 12 / 0 | `STRING` |
| [Video Decensor (Upload)](#node-2) | `LadaVideoDecensor` | 12 / 0 | `STRING` |
| [Video Downloader from URL](#node-3) | `LadaVideoDownloader` | 3 / 0 | `STRING` |

<a name="node-1"></a>

### Video Decensor (Path Input)

工作流标识 `LadaVideoDecensorPath`　·　菜单 `Video Restoration`

```mermaid
flowchart LR
    N["Video Decensor (Path Input)"]
    A["video_path · STRING<br/>detection_model · COMBO<br/>restoration_model · COMBO<br/>device · COMBO<br/>另有 8 项"] -->|必填| N
    N -->|输出| Z["video_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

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

<a name="node-2"></a>

### Video Decensor (Upload)

工作流标识 `LadaVideoDecensor`　·　菜单 `Video Restoration`

```mermaid
flowchart LR
    N["Video Decensor (Upload)"]
    A["video_path · COMBO<br/>detection_model · COMBO<br/>restoration_model · COMBO<br/>device · COMBO<br/>另有 8 项"] -->|必填| N
    N -->|输出| Z["video_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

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

<a name="node-3"></a>

### Video Downloader from URL

工作流标识 `LadaVideoDownloader`　·　菜单 `Video Restoration`

```mermaid
flowchart LR
    N["Video Downloader from URL"]
    A["url · STRING<br/>filename · STRING<br/>overwrite · BOOLEAN"] -->|必填| N
    N -->|输出| Z["video_path · STRING"]
    style N fill:#ede9fe,stroke:#8b5cf6,color:#4c1d95
    style A fill:#e0f2fe,stroke:#0284c7,color:#0c4a6e
    style Z fill:#ccfbf1,stroke:#0d9488,color:#134e4a
```

| 方向 | 端口或参数 | 数据类型 | 说明或取值 |
|:---|:---|:---|:---|
| 必填 | `url` | `STRING` | 文本 |
| 必填 | `filename` | `STRING` | 文本 |
| 必填 | `overwrite` | `BOOLEAN` | 布尔值 |
| 输出 1 | `video_path` | `STRING` | 文本 |

<a name="original"></a>

## 原版说明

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
