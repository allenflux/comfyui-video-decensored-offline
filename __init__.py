import os
import sys

# Add lada submodule directory to sys.path so we can import lada package
submodule_dir = os.path.join(os.path.dirname(__file__), "lada")
if os.path.exists(submodule_dir) and submodule_dir not in sys.path:
    sys.path.insert(0, submodule_dir)

# Initialize custom environment setups if necessary (e.g. macOS paths)
if sys.platform == "darwin":
    brew_lib = "/opt/homebrew/lib"
    if os.path.exists(brew_lib):
        current_dyld = os.environ.get("DYLD_FALLBACK_LIBRARY_PATH", "")
        if brew_lib not in current_dyld:
            os.environ["DYLD_FALLBACK_LIBRARY_PATH"] = f"{brew_lib}:{current_dyld}".strip(":")

# Import custom nodes
from .video_decensor import LadaVideoDecensorNode, LadaVideoDecensorPathNode, LadaVideoDownloaderNode

NODE_CLASS_MAPPINGS = {
    "LadaVideoDecensor": LadaVideoDecensorNode,
    "LadaVideoDecensorPath": LadaVideoDecensorPathNode,
    "LadaVideoDownloader": LadaVideoDownloaderNode
}

NODE_DISPLAY_NAME_MAPPINGS = {
    "LadaVideoDecensor": "Video Decensor (Upload)",
    "LadaVideoDecensorPath": "Video Decensor (Path Input)",
    "LadaVideoDownloader": "Video Downloader from URL"
}

WEB_DIRECTORY = "./web"

__all__ = ["NODE_CLASS_MAPPINGS", "NODE_DISPLAY_NAME_MAPPINGS", "WEB_DIRECTORY"]
