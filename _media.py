from pathlib import Path
import os

def input_path(value):
    import folder_paths
    roots = [Path(f()).resolve() for f in (folder_paths.get_input_directory,folder_paths.get_temp_directory,folder_paths.get_output_directory)]
    roots.extend(Path(d).resolve() for d in os.getenv("LADA_MEDIA_DIRS","").split(os.pathsep) if d and Path(d).is_absolute())
    path = (roots[0]/value).resolve()
    if not any(path.is_relative_to(root) for root in roots) or path.suffix.lower() not in {".mp4",".mov",".mkv",".webm",".avi",".gif"}:
        raise ValueError("video_path 必须是 ComfyUI input、output、temp 或 LADA_MEDIA_DIRS 已授权目录中的视频。")
    if not path.is_file():
        raise FileNotFoundError("所选 video_path 在本地媒体目录中不存在。")
    return str(path)

def output_prefix(prefix, output_dir, fmt):
    root = Path(output_dir).resolve()
    path = (root/prefix).resolve()
    if fmt not in {"mp4","mkv","mov","webm","gif"} or path==root or not path.is_relative_to(root):
        raise ValueError("filename_prefix 仅能指定 ComfyUI output 目录内的前缀，format 必须是支持的视频格式。")
    path.parent.mkdir(parents=True,exist_ok=True)
    return str(path.parent),path.name

def model_file(key, name):
    import folder_paths
    roots = [Path(r).resolve() for r in folder_paths.get_folder_paths("lada_"+key)]
    if not Path(name).is_absolute() and ".." not in Path(name).parts and Path(name).suffix.lower() in {".pt",".pth",".safetensors"}:
        for root in roots:
            p=(root/name).resolve()
            if p.is_relative_to(root) and p.is_file():
                return str(p)
    raise FileNotFoundError(f"Lada 的 {key}_model={name!r} 缺失或路径不允许。请将可信纯参数文件放入 ComfyUI/models/lada/{key}/。")

def download(url, filename, overwrite):
    import folder_paths
    import tempfile
    import requests
    from urllib.parse import urlsplit
    from ._media_guard import PublicHTTPSAdapter, validate_media_url
    validate_media_url(url)
    name = filename.strip() or Path(urlsplit(url).path).name
    if name!=Path(name).name or Path(name).suffix.lower() not in {".mp4",".mov",".mkv",".webm",".avi",".gif"}:
        raise ValueError("filename 必须是无路径的本地视频文件名，例如 sample.mp4。")
    input_dir=Path(folder_paths.get_input_directory()).resolve()
    root=input_dir/"lada-downloads"
    if root.is_symlink():
        raise ValueError("下载目录不可为符号链接。")
    root.mkdir(exist_ok=True)
    path=root/name
    if path.is_symlink() or (path.exists() and not overwrite):
        raise FileExistsError("视频已存在或为符号链接，请更换 filename。")
    tmp=None
    try:
        with requests.Session() as session:
            session.trust_env=False
            session.mount("https://", PublicHTTPSAdapter())
            import time as _time
            _deadline = _time.monotonic() + float(os.getenv("LADA_DOWNLOAD_TIMEOUT_SECONDS", "600"))
            with session.get(url,timeout=(10,60),stream=True,allow_redirects=False) as response:
                if not 200<=response.status_code<300:
                    raise RuntimeError(f"视频直链返回 HTTP {response.status_code}。请提供无需跳转的 HTTPS 地址。")
                _cl = str(response.headers.get("Content-Length") or "").strip()
                if _cl.isdigit() and int(_cl) > (2<<30):
                    raise ValueError("视频超过单文件 2 GiB 上限。")
                with tempfile.NamedTemporaryFile(dir=root,delete=False) as f:
                    tmp=Path(f.name)
                    for chunk in response.iter_content(262144):
                        if _time.monotonic() > _deadline:
                            raise TimeoutError("视频下载超过总时长上限。")
                        if f.tell()+len(chunk)>2<<30:raise ValueError("视频超过单文件 2 GiB 上限。")
                        f.write(chunk)
        if not tmp.stat().st_size:
            raise ValueError("远程视频内容为空。")
        if overwrite:
            os.replace(tmp,path)
        else:
            os.link(tmp,path)
    finally:
        if tmp is not None:tmp.unlink(missing_ok=True)
    return (str(path.relative_to(input_dir)),)
