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
