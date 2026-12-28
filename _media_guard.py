"""Only deployment-approved HTTPS media origins are accepted."""
import ipaddress, os, socket
from urllib.parse import urlsplit

def validate_media_url(url, env_name):
    parsed = urlsplit(url)
    host = (parsed.hostname or "").rstrip(".").lower()
    allow = {v.strip().lower().rstrip(".") for v in os.getenv(env_name, "").split(",") if v.strip()}
    if parsed.scheme != "https" or parsed.port not in (443, None) or parsed.username is not None or not host or host not in allow:
        raise ValueError(f"媒体输入仅接受已授权的 HTTPS 地址。请将域名配置到 {env_name}，例如 media.example.com。")
    for item in socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM):
        address = ipaddress.ip_address(item[4][0])
        if not address.is_global or address.is_multicast or address.is_reserved:
            raise ValueError(f"{env_name} 仅允许公网 HTTPS 媒体主机。")
