
# [comfyui-offline] 运行前内存预检与离线安全辅助加载
def _load_offline_mem_helper():
    import importlib.util as _iu, os as _os, sys as _sys
    _k = '_comfy_offline_mem_20631060c3'
    _m = _sys.modules.get(_k)
    if _m is None:
        _p = _os.path.normpath(_os.path.join(_os.path.dirname(_os.path.abspath(__file__)), '.', '_offline_memory.py'))
        _sp = _iu.spec_from_file_location(_k, _p)
        _m = _iu.module_from_spec(_sp)
        _sys.modules[_k] = _m
        _sp.loader.exec_module(_m)
    return _m
_om = _load_offline_mem_helper()
import os
import sys
import torch
import numpy as np
from fractions import Fraction
import gc

# Helper functions to query system devices and encoders dynamically
def get_available_devices():
    devices = ["Auto", "cuda", "mps", "cpu"]
    try:
        if torch.cuda.is_available():
            cuda_device_count = torch.cuda.device_count()
            for i in range(cuda_device_count):
                devices.append(f"cuda:{i}")
            if "cuda" not in devices:
                devices.append("cuda")
        
        # Deduplicate preserving order
        seen = set()
        devices = [x for x in devices if not (x in seen or seen.add(x))]
    except Exception:
        pass
    return devices

def get_available_encoders():
    standard_encoders = ["preset", "libx264", "libx265", "h264_videotoolbox", "hevc_videotoolbox", "h264_nvenc", "hevc_nvenc", "h264_qsv", "hevc_qsv"]
    return standard_encoders


def get_all_presets():
    presets = []
    try:
        import csv
        csv_path = os.path.join(os.path.dirname(__file__), 'lada', 'lada', 'utils', 'encoding_presets.csv')
        if os.path.exists(csv_path):
            with open(csv_path, mode='r', newline='', encoding='utf-8') as csvfile:
                reader = csv.DictReader(csvfile, delimiter='|')
                for row in reader:
                    presets.append(row["preset_name"])
    except Exception as e:
        print(f"[Lada Video Decensor] Warning reading presets: {e}")
        
    if not presets:
        presets = [
            "h264-cpu-uhq", "h264-cpu-fast", "h264-apple-gpu-balanced", "hevc-apple-gpu-balanced", 
            "hevc-nvidia-gpu-hq", "hevc-nvidia-gpu-balanced", "hevc-nvidia-gpu-uhq",
            "hevc-intel-gpu-hq", "hevc-intel-gpu-balanced", "h264-nvidia-gpu-fast", "av1-cpu-uhq"
        ]
    return presets

from ._media import input_path, output_prefix, model_file, download
import folder_paths

# Setup standard model paths under ComfyUI/models/lada/
LADA_MODELS_DIR = os.path.join(folder_paths.models_dir, "lada")
LADA_DETECTION_DIR = os.path.join(LADA_MODELS_DIR, "detection")
LADA_RESTORATION_DIR = os.path.join(LADA_MODELS_DIR, "restoration")



# Register paths with ComfyUI folder_paths manager
folder_paths.add_model_folder_path("lada_detection", LADA_DETECTION_DIR)
folder_paths.add_model_folder_path("lada_restoration", LADA_RESTORATION_DIR)

class LadaVideoDecensorNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        import folder_paths

        # Retrieve registered list of detection and restoration models
        detection_files = folder_paths.get_filename_list("lada_detection")
        restoration_files = folder_paths.get_filename_list("lada_restoration")

        # Fallback defaults if folders are empty
        if not detection_files:
            detection_files = ["lada_mosaic_detection_model_v4_accurate.pt", "lada_mosaic_detection_model_v4_fast.pt", "lada_mosaic_detection_model_v2.pt"]
        if not restoration_files:
            restoration_files = ["lada_mosaic_restoration_model_generic_v1.2.pth"]

        # Get video files in input folder
        try:
            input_dir = folder_paths.get_input_directory()
            input_files = []
            video_extensions = ('.mp4', '.mkv', '.avi', '.mov', '.webm', '.gif')
            for root, dirs, files in os.walk(input_dir):
                for file in files:
                    if file.lower().endswith(video_extensions):
                        rel_path = os.path.relpath(os.path.join(root, file), input_dir)
                        input_files.append(rel_path)
            video_files = sorted(input_files)
        except Exception:
            video_files = []
        if not video_files:
            video_files = ["None"]

        # Get encoding presets
        presets = get_all_presets()
        default_preset = "h264-cpu-fast"
        # macOS: force H.264 default for native QuickTime/Finder compatibility
        if sys.platform == "darwin" and "h264-apple-gpu-balanced" in presets:
            default_preset = "h264-apple-gpu-balanced"
        if default_preset not in presets:
            default_preset = presets[0]

        # Available encoders
        encoders = get_available_encoders()

        return {
            "required": {
                "video_path": (video_files,),
                "detection_model": (detection_files,),
                "restoration_model": (restoration_files,),
                "device": (get_available_devices(), {"default": "Auto"}),
                "max_clip_length": ("INT", {"default": 350, "min": 20, "max": 500, "step": 10}),
                "detect_face_mosaics": ("BOOLEAN", {"default": False}),
                "fp16": ("BOOLEAN", {"default": True}),
                "encoding_preset": (presets, {"default": default_preset}),
                "encoder": (encoders, {"default": "preset"}),
                "encoder_options": ("STRING", {"default": "-crf 22 -preset fast"}),
                "filename_prefix": ("STRING", {"default": "Lada_Decensor"}),
                "format": (["mp4", "mkv", "mov", "webm", "gif"], {"default": "mp4"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("video_path",)
    FUNCTION = "restore_video_direct"
    CATEGORY = "Video Restoration"
    OUTPUT_NODE = True

    def restore_video_direct(self, video_path, detection_model, restoration_model, device, max_clip_length, detect_face_mosaics, fp16, encoding_preset, encoder, encoder_options, filename_prefix, format):
        return _run_decensor_pipeline(video_path, detection_model, restoration_model, device, max_clip_length, detect_face_mosaics, fp16, encoding_preset, encoder, encoder_options, filename_prefix, format)


def _run_decensor_pipeline(video_path, detection_model, restoration_model, device, max_clip_length, detect_face_mosaics, fp16, encoding_preset, encoder, encoder_options, filename_prefix, format):
    """Shared processing logic for both decensor nodes."""
    import folder_paths

    if not video_path or video_path.strip() in ("", "None"):
        raise FileNotFoundError("No input video file provided.")

    video_path = video_path.strip()

    input_full_path = input_path(video_path)
    output_dir = folder_paths.get_output_directory()
    target_dir, file_prefix = output_prefix(filename_prefix, output_dir, format)
    is_external = False
    detection_path = model_file("detection", detection_model)
    restoration_path = model_file("restoration", restoration_model)
    try:
        from .lada.lada.restorationpipeline import load_models
        from .lada.lada.utils import video_utils
    except (ImportError, OSError) as exc:
        raise RuntimeError(f"Lada 复原后端缺失 {exc}。请按 lada/pyproject.toml 提供匹配的 PyAV、OpenCV、Ultralytics、MMEngine 及对应推理依赖。") from exc

    # Generate filename with counter
    counter = 1
    while True:
        filename = f"{file_prefix}_{counter:05}.{format}"
        candidate_path = os.path.join(target_dir, filename)
        if not os.path.lexists(candidate_path):
            output_full_path = candidate_path
            break
        counter += 1

    import tempfile
    temp_session = tempfile.TemporaryDirectory(prefix="lada-")
    temp_dir = temp_session.name

    # Resolve device
    if device == "Auto":
        import comfy.model_management
        target_device = comfy.model_management.get_torch_device()
    else:
        target_device = torch.device(device)

    if target_device.type == "cpu":
        fp16 = False

    restoration_name = "basicvsrpp" if ("generic" in restoration_model.lower() or "basicvsrpp" in restoration_model.lower()) else "deepmosaics"

    detection_net, restoration_net, pad_mode = load_models(
        device=target_device,
        mosaic_restoration_model_name=restoration_name,
        mosaic_restoration_model_path=restoration_path,
        mosaic_restoration_config_path=None,
        mosaic_detection_model_path=detection_path,
        fp16=fp16,
        detect_face_mosaics=detect_face_mosaics
    )

    # Resolve encoder preset or custom options
    if encoder == "preset":
        resolved_encoder = "libx264"
        resolved_encoder_options = ""
        try:
            import csv
            csv_path = os.path.join(os.path.dirname(video_utils.__file__), 'encoding_presets.csv')
            if os.path.exists(csv_path):
                with open(csv_path, mode='r', newline='', encoding='utf-8') as csvfile:
                    reader = csv.DictReader(csvfile, delimiter='|')
                    for row in reader:
                        if row["preset_name"] == encoding_preset:
                            resolved_encoder = row["encoder_name"]
                            resolved_encoder_options = row["encoder_options"]
                            break
        except Exception as e:
            print(f"[Lada Video Decensor] Warning resolving preset: {e}")
        encoder = resolved_encoder
        encoder_options = resolved_encoder_options
    else:
        if "videotoolbox" in encoder.lower() and "-crf" in encoder_options:
            encoder_options = "-q:v 55"
        elif "nvenc" in encoder.lower() and "-crf" in encoder_options:
            encoder_options = "-preset p4 -rc constqp -qp 23"
        elif "qsv" in encoder.lower() and "-crf" in encoder_options:
            encoder_options = "-global_quality 23"

    # Execute FrameRestorer pipeline
    from .lada.lada.restorationpipeline.frame_restorer import FrameRestorer
    from .lada.lada.utils.video_utils import VideoWriter, get_video_meta_data
    from .lada.lada.utils.threading_utils import STOP_MARKER, ErrorMarker
    from .lada.lada.utils import audio_utils
    import pathlib

    video_metadata = get_video_meta_data(input_full_path)
    print(f"[Lada Video Decensor] Starting decensoring on '{input_full_path}' ({video_metadata.frames_count} frames)...")
    print(f"[Lada Video Decensor] Output path: '{output_full_path}'")

    frame_restorer = FrameRestorer(
        device=target_device,
        video_file=input_full_path,
        max_clip_length=max_clip_length,
        mosaic_restoration_model_name=restoration_name,
        mosaic_detection_model=detection_net,
        mosaic_restoration_model=restoration_net,
        preferred_pad_mode=pad_mode
    )

    video_tmp_file_output_path = os.path.join(temp_dir, f"{os.path.basename(os.path.splitext(output_full_path)[0])}.tmp{os.path.splitext(output_full_path)[1]}")
    pathlib.Path(output_full_path).parent.mkdir(exist_ok=True, parents=True)

    import comfy.utils
    comfy_pbar = comfy.utils.ProgressBar(video_metadata.frames_count)

    success = True
    try:
        frame_restorer.start()
        with VideoWriter(video_tmp_file_output_path, video_metadata.video_width, video_metadata.video_height,
                         video_metadata.video_fps_exact, encoder=encoder, encoder_options=encoder_options,
                         time_base=video_metadata.time_base, mp4_fast_start=False) as video_writer:
            processed_count = 0
            for elem in frame_restorer:
                if elem is STOP_MARKER or isinstance(elem, ErrorMarker):
                    success = False
                    print("[Lada Video Decensor] Error: frame restorer stopped prematurely")
                    break
                (restored_frame, restored_frame_pts) = elem
                video_writer.write(restored_frame, restored_frame_pts, bgr2rgb=True)
                processed_count += 1
                comfy_pbar.update(1)
                if processed_count % 100 == 0 or processed_count >= video_metadata.frames_count:
                    percent = (processed_count / video_metadata.frames_count) * 100
                    sys.stdout.write(f"\r[Lada Video Decensor] Restoring video: {processed_count}/{video_metadata.frames_count} frames ({percent:.1f}%) processed.")
                    sys.stdout.flush()
            if processed_count > 0:
                sys.stdout.write("\n")
                sys.stdout.flush()
    except Exception as e:
        success = False
        print(f"[Lada Video Decensor] Error during export: {e}")
        raise e
    finally:
        frame_restorer.stop()

    if success:
        print("[Lada Video Decensor] Processing audio and merging into final output video...")
        try:
            audio_utils.combine_audio_video_files(video_metadata, video_tmp_file_output_path, output_full_path)
        except Exception as e:
            print(f"[Lada Video Decensor] Warning: Failed to merge audio ({e}). Copying video only.")
            import shutil
            shutil.copy2(video_tmp_file_output_path, output_full_path)

        if os.path.exists(video_tmp_file_output_path):
            os.remove(video_tmp_file_output_path)
        print(f"[Lada Video Decensor] Completed! Restored video saved to '{output_full_path}'")

    else:
        if os.path.exists(video_tmp_file_output_path):
            os.remove(video_tmp_file_output_path)
        raise RuntimeError("Lada Video Decensor failed to process video.")

    # Free cached memory
    if target_device.type == 'cuda':
        _om.guarded_cuda_empty_cache()
    elif target_device.type == 'mps' and hasattr(torch.mps, 'empty_cache'):
        torch.mps.empty_cache()
    gc.collect()

    # Build preview dict
    output_basename = os.path.basename(output_full_path)
    if is_external:
        subfolder = ""
    else:
        try:
            rel_path = os.path.relpath(output_full_path, output_dir)
            subfolder = os.path.dirname(rel_path)
        except Exception:
            subfolder = ""
    filename = output_basename

    ext = os.path.splitext(output_basename)[1].lower()
    if ext == ".mp4":
        mime_format = "video/mp4"
    elif ext == ".webm":
        mime_format = "video/webm"
    elif ext == ".gif":
        mime_format = "image/gif"
    else:
        mime_format = f"video/{ext.strip('.')}"

    preview = {
        "filename": filename,
        "subfolder": subfolder,
        "type": "output",
        "format": mime_format,
    }

    return {
        "ui": {"gifs": [preview]},
        "result": (output_full_path,)
    }


class LadaVideoDecensorPathNode:
    """Decensor node that accepts video_path as a STRING input (for pipeline/URL use)."""
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        import folder_paths

        detection_files = folder_paths.get_filename_list("lada_detection")
        restoration_files = folder_paths.get_filename_list("lada_restoration")

        if not detection_files:
            detection_files = ["lada_mosaic_detection_model_v4_accurate.pt", "lada_mosaic_detection_model_v4_fast.pt", "lada_mosaic_detection_model_v2.pt"]
        if not restoration_files:
            restoration_files = ["lada_mosaic_restoration_model_generic_v1.2.pth"]

        presets = get_all_presets()
        default_preset = "h264-cpu-fast"
        # macOS: force H.264 default for native QuickTime/Finder compatibility
        if sys.platform == "darwin" and "h264-apple-gpu-balanced" in presets:
            default_preset = "h264-apple-gpu-balanced"
        if default_preset not in presets:
            default_preset = presets[0]

        encoders = get_available_encoders()

        return {
            "required": {
                "video_path": ("STRING", {"forceInput": True}),
                "detection_model": (detection_files,),
                "restoration_model": (restoration_files,),
                "device": (get_available_devices(), {"default": "Auto"}),
                "max_clip_length": ("INT", {"default": 350, "min": 20, "max": 500, "step": 10}),
                "detect_face_mosaics": ("BOOLEAN", {"default": False}),
                "fp16": ("BOOLEAN", {"default": True}),
                "encoding_preset": (presets, {"default": default_preset}),
                "encoder": (encoders, {"default": "preset"}),
                "encoder_options": ("STRING", {"default": "-crf 22 -preset fast"}),
                "filename_prefix": ("STRING", {"default": "Lada_Decensor"}),
                "format": (["mp4", "mkv", "mov", "webm", "gif"], {"default": "mp4"}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("video_path",)
    FUNCTION = "restore_video_from_path"
    CATEGORY = "Video Restoration"
    OUTPUT_NODE = True

    def restore_video_from_path(self, video_path, detection_model, restoration_model, device, max_clip_length, detect_face_mosaics, fp16, encoding_preset, encoder, encoder_options, filename_prefix, format):
        return _run_decensor_pipeline(video_path, detection_model, restoration_model, device, max_clip_length, detect_face_mosaics, fp16, encoding_preset, encoder, encoder_options, filename_prefix, format)


class LadaVideoDownloaderNode:
    def __init__(self):
        pass

    @classmethod
    def INPUT_TYPES(s):
        return {
            "required": {
                "url": ("STRING", {"default": "", "multiline": False}),
                "filename": ("STRING", {"default": "", "multiline": False}),
                "overwrite": ("BOOLEAN", {"default": True}),
            }
        }

    RETURN_TYPES = ("STRING",)
    RETURN_NAMES = ("video_path",)
    FUNCTION = "download_video"
    CATEGORY = "Video Restoration"

    def download_video(self, url, filename, overwrite):
        return download(url,filename,overwrite)
