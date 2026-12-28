"""Model data only. Never call an unpickling fallback for a ComfyUI checkpoint."""
from pathlib import Path
import torch

def state_dict(filename):
    path = Path(filename)
    if not path.is_file() or path.suffix.lower() not in {".pt", ".pth", ".safetensors"}:
        raise ValueError("Lada 需要本地 .pt、.pth 纯参数文件或 .safetensors 文件。")
    try:
        if path.suffix.lower() == ".safetensors":
            from safetensors.torch import load_file
            data = load_file(str(path), device="cpu")
        else:
            data = torch.load(str(path), map_location="cpu", weights_only=True)
    except Exception as exc:
        raise RuntimeError(f"Lada 拒绝加载 {path.name}。请使用可信发布者提供的纯 state_dict 或 .safetensors，不接受完整 Python 对象。") from exc
    if isinstance(data, dict):
        for name in ("state_dict", "params_ema", "params", "ema", "model"):
            if isinstance(data.get(name), dict):
                data = data[name]
                break
    if not isinstance(data, dict) or not data or not all(isinstance(k,str) and isinstance(v,torch.Tensor) for k,v in data.items()):
        raise ValueError(f"Lada 权重 {path.name} 需要非空的字符串到张量映射。")
    return {key.removeprefix("module."): value for key,value in data.items()}

def load_checkpoint(model, filename, map_location="cpu", logger=None, strict=False):
    tensors = state_dict(filename)
    if not set(tensors).intersection(model.state_dict()):
        raise ValueError("Lada 权重参数与目标模型不匹配。请核对所选的复原模型。")
    return model.load_state_dict(tensors, strict=strict)

def detector(path):
    """Use a trusted architecture supplied by the installed ultralytics library."""
    import re
    from pathlib import Path
    tensors = state_dict(path)
    import ultralytics
    import yaml
    from ultralytics.nn.tasks import SegmentationModel
    model_file = Path(ultralytics.__file__).resolve().parent / "cfg" / "models" / "11" / "yolo11-seg.yaml"
    if not model_file.is_file():
        raise FileNotFoundError("当前 Ultralytics 缺少 cfg/models/11/yolo11-seg.yaml，请使用与 Lada 兼容的版本。")
    config = yaml.safe_load(model_file.read_text(encoding="utf-8"))
    # The trusted library YAML supplies every model class. Weight files only carry tensors.
    if "model.0.conv.weight" not in tensors:
        raise ValueError("detection_model 需要 YOLO11 分割模型的纯参数文件。")
    channels = tensors["model.0.conv.weight"].shape[0]
    scale = re.search(r'yolo11([nsm lx])-seg'.replace(" ", ""), Path(path).stem.lower())
    if scale:
        scale = scale.group(1)
    elif channels in (16,32,96):
        scale = {16:"n",32:"s",96:"x"}[channels]
    else:
        raise ValueError("无法确认模型规模。请在 detection_model 文件名中标明 yolo11n-seg、yolo11s-seg、yolo11m-seg、yolo11l-seg 或 yolo11x-seg。")
    config["scale"] = scale
    key = next((k for k in tensors if re.fullmatch(r"model\.\d+\.cv3\.0\.2\.weight",k)), None)
    nc = int(tensors[key].shape[0]) if key else 2
    if nc not in (1,2):
        raise ValueError("Lada 检测模型应为单类或双类分割模型。")
    net = SegmentationModel(cfg=config, ch=3, nc=nc, verbose=False)
    net.load_state_dict(tensors, strict=True)
    net.task = "segment"
    net.names = {0:"mosaic"} if nc==1 else {0:"mosaic",1:"face"}
    net.args = {"task":"segment","imgsz":640}
    return net.eval()
