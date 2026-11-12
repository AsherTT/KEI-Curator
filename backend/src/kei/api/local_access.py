"""M2可信本机入口：回环连接、受信Host及浏览器同源检查。"""

from ipaddress import ip_address
from urllib.parse import urlsplit

from starlette.datastructures import Headers, MutableHeaders
from starlette.middleware.trustedhost import TrustedHostMiddleware
from starlette.responses import JSONResponse
from starlette.types import ASGIApp, Message, Receive, Scope, Send

LOCAL_RESPONSE_HEADERS = {
    "Cross-Origin-Resource-Policy": "same-origin",
    "X-Content-Type-Options": "nosniff",
    "Cache-Control": "no-store",
}


def _origin(value: str) -> tuple[str, str, int] | None:
    if (
        any(character.isspace() or ord(character) < 32 for character in value)
        or "?" in value
        or "#" in value
        or value.endswith(":")
    ):
        return None
    try:
        url = urlsplit(value)
        if (
            url.scheme not in ("http", "https")
            or not url.hostname
            or url.username is not None
            or url.password is not None
            or url.path
            or url.query
            or url.fragment
        ):
            return None
        port = (
            url.port if url.port is not None else (443 if url.scheme == "https" else 80)
        )
        if not 1 <= port <= 65535:
            return None
        return url.scheme, url.hostname.lower(), port
    except ValueError:
        return None


class LocalAccessMiddleware:
    """本机进程可信；不提供账号身份或远程访问认证。"""

    def __init__(self, app: ASGIApp) -> None:
        self.app = TrustedHostMiddleware(
            app, allowed_hosts=["127.0.0.1", "localhost", "[::1]"], www_redirect=False
        )

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] != "http":
            await self.app(scope, receive, send)
            return

        async def protected_send(message: Message) -> None:
            if message["type"] == "http.response.start":
                response_headers = MutableHeaders(scope=message)
                response_headers.update(LOCAL_RESPONSE_HEADERS)
            await send(message)

        peer = scope.get("client")
        try:
            local = peer is not None and ip_address(peer[0]).is_loopback
        except ValueError:
            local = False
        if not local:
            await JSONResponse({"detail": "当前仅允许本机访问。"}, status_code=403)(
                scope, receive, protected_send
            )
            return
        headers = Headers(scope=scope)
        host = headers.getlist("host")
        expected = _origin(f"{scope['scheme']}://{host[0]}") if len(host) == 1 else None
        if expected is None:
            await JSONResponse({"detail": "访问地址无效。"}, status_code=400)(
                scope, receive, protected_send
            )
            return
        origins = headers.getlist("origin")
        if len(origins) > 1 or (origins and _origin(origins[0]) != expected):
            await JSONResponse(
                {"detail": "请从本机工作台或本机接口页面操作。"}, status_code=403
            )(scope, receive, protected_send)
            return
        sites = headers.getlist("sec-fetch-site")
        if len(sites) > 1 or (sites and sites[0] not in ("same-origin", "none")):
            await JSONResponse(
                {"detail": "不允许其它网站访问本机数据服务。"}, status_code=403
            )(scope, receive, protected_send)
            return

        await self.app(scope, receive, protected_send)
