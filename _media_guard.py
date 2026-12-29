"""Direct HTTPS downloads from public addresses, independent of service credentials."""
import ipaddress
import socket
from urllib.parse import urlsplit

from requests.adapters import HTTPAdapter
from urllib3 import HTTPSConnectionPool
from urllib3.exceptions import ConnectTimeoutError, NewConnectionError
from urllib3.util import connection


def parse_media_url(url, *, default_port_only=True):
    if not isinstance(url, str) or any(ord(c) < 32 or ord(c) == 127 for c in url):
        raise ValueError("请提供有效的 HTTPS 媒体地址。")
    parsed = urlsplit(url)
    if (parsed.scheme != "https" or not parsed.hostname or parsed.username is not None
            or parsed.port == 0 or "%" in parsed.hostname or "\\" in parsed.netloc
            or any(c.isspace() for c in parsed.netloc)):
        raise ValueError("请提供不含用户名和密码的 HTTPS 媒体地址。")
    if default_port_only and parsed.port not in (None, 443):
        raise ValueError("媒体下载仅支持 HTTPS 端口 443。")
    return parsed


def _addresses(host, port):
    try:
        answers = socket.getaddrinfo(host, port, type=socket.SOCK_STREAM)
        addresses = {ipaddress.ip_address(info[4][0]): None for info in answers}
    except (OSError, UnicodeError, ValueError) as exc:
        raise ValueError("无法解析媒体地址。") from exc
    if not addresses:
        raise ValueError("无法解析媒体地址。")
    for address in addresses:
        if isinstance(address, ipaddress.IPv6Address):
            if address.sixtofour or address.teredo or address in ipaddress.ip_network("64:ff9b::/96"):
                raise ValueError("媒体下载仅支持公网地址。")
            address = address.ipv4_mapped or address
        if not address.is_global or address.is_multicast or address.is_reserved:
            raise ValueError("媒体下载仅支持公网地址。")
    return addresses


def validate_media_url(url, *, default_port_only=True):
    parsed = parse_media_url(url, default_port_only=default_port_only)
    _addresses(parsed.hostname, parsed.port or 443)


class _PublicConnection(HTTPSConnectionPool.ConnectionCls):
    def _new_conn(self):
        # Resolve again at connect time and dial only the checked numeric address.
        # Keep the original hostname for Host, TLS SNI and certificate verification.
        last = None
        for address in _addresses(self.host, self.port or 443):
            try:
                return connection.create_connection(
                    (str(address), self.port or 443), timeout=self.timeout,
                    source_address=self.source_address, socket_options=self.socket_options,
                )
            except OSError as exc:
                last = exc
        if isinstance(last, TimeoutError):
            raise ConnectTimeoutError(self, "Media connection timed out") from last
        raise NewConnectionError(self, "Media connection failed") from last


class _PublicPool(HTTPSConnectionPool):
    ConnectionCls = _PublicConnection


class PublicHTTPSAdapter(HTTPAdapter):
    def init_poolmanager(self, *args, **kwargs):
        super().init_poolmanager(*args, **kwargs)
        self.poolmanager.pool_classes_by_scheme = {"https": _PublicPool}

    def proxy_manager_for(self, proxy, **kwargs):
        raise ValueError("媒体下载不支持外部代理。")
