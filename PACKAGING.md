# comfyui-video-decensored-offline 1.0.5

视频下载支持任意公网域名的 HTTPS 直链，端口 443。保留输入目录、文件名、覆盖策略、大小和超时限制。

## 历史记录

# comfyui-video-decensored-offline 1.0.3

基于 1.0.2 版本的离线包，源包 SHA-256 为 `fd4a1bab8c41e9cf259a60bfb112be052f0b912f4937a9c831031fc90de1755d`。保留节点 ID、工作流参数、依赖与许可证。使用 Linux x86_64、CPython 3.12 和 ComfyUI 0.48.1，安装选项 `--mode local --no-deps --exit-on-fail`。

## 内存预检

按类型提升和输出缓冲区宽度估算 cat 和 stack，按填充值推断 full 的默认类型。repeat_interleave 按实际重复总量和每项元素数计算。沿用原来 64 MiB 的预检门槛和 ComfyUI 的内存检查接口。预检针对输出张量，不涵盖所有算子的内部临时空间。

补丁在 2.5 GiB 无网络 CPU 容器通过类型、输出尺寸、拒绝与恢复回归。每个适用模块覆盖 9 个生产阈值边界，超预算场景用拦截后端验证。GPU 异步路径只做接口检查。最终 ZIP 的 SHA-256、单包断网启动、注册核验与签名状态见按版本配套的外部发布记录。未单独承诺所有业务模型推理均通过。

## 上一版打包记录

# comfyui-video-decensored-offline 1.0.2

本版本适用于 Linux x86_64、CPython 3.12、ComfyUI 0.48.1。使用 `--mode local --no-deps --exit-on-fail`，解压到独立节点目录。

本版保留 3 项原有图节点 ID。独立断网启动、节点定义和摘要以实际发布的运行报告为准。启动验证不涵盖所有模型或外部服务。授权说明和基线摘要见 DISTRIBUTION.md。请保留各组件的许可。

## 基线打包记录

# Packaging & Hardening Summary — `comfyui-video-decensored-offline`

| Field | Value |
| --- | --- |
| Package Name | `comfyui-video-decensored-offline` |
| Version | `1.0.1` |
| PublisherId | `allenflux` |
| Python Files Modified | `6` / `184` |
| OOM Preflight Call Sites Guarded | `0` |
| HuggingFace Calls Hardened (`local_files_only=True`) | `0` |
| Runtime `pip` Calls Neutralized | `0` |
| `torch.cuda.empty_cache()` Guarded | `7` |
| Public Sanitization | 公开化元数据脱敏 |
| Non-Runtime Bloat / Venv Files Stripped | `4` |
| Syntax Check (`compile` all `.py`) | **PASS** (`0` compiled) |
| Strict Public Safety Scan (text + binary) | **PASS** (0 internal domains/IPs/secrets) |


## 本次离线审查

保留 Lada 0.11.1-dev 推理源文件、逐文件 SPDX 声明和 lada/LICENSES 下的原始许可；去除 GUI 预览截图、训练数据工具、无关模型和独立安装脚本。未在主进程修改 torch.load、第三方 NMS 默认参数、sys.path 或 gettext 全局设置。模型只读取本地 ComfyUI/models/lada/detection 和 restoration 下的纯张量文件。支持 .safetensors、受限 weights_only=True 的 .pt 和 .pth 参数字典；拒绝完整 Python 对象、未受信的配置和隐式模型下载。YOLO11 分割架构来自部署的 Ultralytics 包，遇到无法推断的模型规模时请在文件名标明 yolo11m-seg 或 yolo11l-seg。原始包含 Python 模型对象的检测权重无法直接使用。复原功能需要已有 OpenCV、Ultralytics、MMEngine 等推理后端，详见 lada/pyproject.toml。视频输入限定为 ComfyUI input、output、temp 和 LADA_MEDIA_DIRS 声明的目录，输出限定在 output 内。视频下载支持任意公网域名的 HTTPS 视频直链（端口 443），不跟随跳转，下载上限 2 GiB。

## Security Hardening (1.0.4, 2026-12-26)

- Added Content-Length pre-check and 600s wall-clock deadline (`LADA_DOWNLOAD_TIMEOUT_SECONDS`) to `_media.py:download`.
