"""Hugging Face dataset 单文件的有界、固定 SHA 快照传输。

协议行为对齐 huggingface_hub v2.4.0（commit 3739729b）的公开 API/resolve 形态，
但传输层独立实现，复用 official.py 的有界读取与错误分类思路：
不引入 SDK、不缓存、不重试、不写磁盘。

关键约束：resolve 端点必然 307 跳转到带 query 的 resolve-cache URL，
因此这里允许且仅允许一次「同仓库、同 SHA、同路径」的受控跳转。
"""

import hashlib
import json
import re
import ssl
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta
from email.utils import parsedate_to_datetime
from http.client import HTTPConnection, HTTPException, HTTPResponse, HTTPSConnection
from socket import SHUT_RDWR, socket
from threading import Event, Timer
from time import monotonic
from typing import Any
from urllib.error import HTTPError, URLError
from urllib.parse import quote, urlencode, urljoin, urlsplit
from urllib.request import (
    HTTPRedirectHandler,
    HTTPSHandler,
    ProxyHandler,
    Request,
    build_opener,
)

from kei.contracts.subscriptions import HttpSnapshot

_HF_HOST = "huggingface.co"
ORIGIN = "https://huggingface.co"


def origin_matches(value: str | None) -> bool:
    """来源 origin 是否指向 HF 根站点（容忍末尾斜杠与大小写）。"""
    if not isinstance(value, str) or not value.strip():
        return False
    try:
        parsed = urlsplit(value.strip())
    except ValueError:
        return False
    return (
        parsed.scheme == "https"
        and parsed.hostname == _HF_HOST
        and parsed.port in (None, 443)
        and parsed.username is None
        and parsed.password is None
        and parsed.path in ("", "/")
        and not parsed.query
        and not parsed.fragment
    )


# 只有这些扩展名按 table/text 处理；其它一律 text（保持 quarantined 由 Catalog 决定）。
_TABLE_SUFFIXES = (".csv", ".xlsx", ".xlsm", ".parquet", ".tsv")


def asset_kind_for(path: str) -> str:
    """按文件扩展名推断资产种类；仅用于绑定校验，不代表已可解析。"""
    lowered = path.lower()
    return "table" if lowered.endswith(_TABLE_SUFFIXES) else "text"


@dataclass(frozen=True)
class HFTarget:
    """绑定到订阅后的固定 HF 目标（已通过契约校验）。"""

    repo_id: str
    path: str
    revision: str


_API_TEMPLATE = "https://huggingface.co/api/datasets/{repo}/revision/{revision}"
_FILE_INFO_TEMPLATE = "https://huggingface.co/api/datasets/{repo}/paths-info/{sha}"
_RESOLVE_TEMPLATE = "https://huggingface.co/datasets/{repo}/resolve/{sha}/{path}"

_SHA_RE = re.compile(r"^[0-9a-f]{40}$")
_CHUNK = 64 * 1024

# HF 专用预算，严于官方来源。
MAX_FILE_BYTES = 1024 * 1024
MAX_META_BYTES = 1024 * 1024
SOCKET_TIMEOUT = 10.0
TOTAL_TIMEOUT = 45.0


class HuggingFaceError(Exception):
    def __init__(self, code: str, retry_not_before: datetime | None = None) -> None:
        self.code = code
        self.retry_not_before = retry_not_before
        super().__init__(code)


@dataclass(frozen=True)
class HFResult:
    content: bytes
    snapshot: HttpSnapshot
    upstream_updated_at: datetime | None
    commit_sha: str


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(
        self, req: Request, fp: Any, code: int, msg: Any, headers: Any, newurl: str
    ) -> None:
        return None


def _ctx() -> ssl.SSLContext:
    context = ssl.create_default_context()
    context.set_alpn_protocols(["http/1.1"])
    return context


def _validate_hf_url(url: str) -> None:
    """只允许 huggingface.co 的 https 路径。

    query 仅允许出现在受控的 resolve-cache 跳转中，由 _is_allowed_jump 单独校验。
    """
    try:
        parsed = urlsplit(url)
        ok = (
            len(url) <= 2000
            and not re.search(r"[\x00-\x20\x7f\\]", url)
            and parsed.scheme == "https"
            and parsed.hostname == _HF_HOST
            and parsed.port in (None, 443)
            and parsed.username is None
            and parsed.password is None
            and not parsed.fragment
        )
    except ValueError:
        ok = False
    if not ok:
        raise HuggingFaceError("unsafe_redirect")


def _safe_component(value: str) -> bool:
    """单个路径分量：非空、不以点开头、不含 .. 段。与 _safe_path 的判据保持一致。"""
    if not value or value in (".", "..") or value.startswith("."):
        return False
    return bool(re.fullmatch(r"[A-Za-z0-9._-]+", value))


def _safe_repo(repo_id: str) -> str:
    parts = repo_id.split("/")
    if len(parts) != 2 or not all(_safe_component(p) for p in parts):
        raise HuggingFaceError("invalid_target")
    return repo_id


def _safe_path(path: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", path) or any(
        part in ("", ".", "..") for part in path.split("/")
    ):
        raise HuggingFaceError("invalid_target")
    return path


def _safe_revision(revision: str) -> str:
    if not all(_safe_component(part) for part in revision.split("/")):
        raise HuggingFaceError("invalid_target")
    return revision


def _header(headers: Any, name: str, *, max_length: int = 500) -> str | None:
    values = headers.get_all(name, [])
    if not values:
        return None
    if len(values) != 1:
        raise HuggingFaceError("invalid_response")
    value = str(values[0])
    if len(value) > max_length or re.search(r"[\x00-\x1f\x7f]", value):
        raise HuggingFaceError("invalid_response")
    return value


def _retry_after(value: str | None) -> datetime:
    now = datetime.now(UTC)
    if value is not None:
        value = value.strip()
        if re.fullmatch(r"[0-9]+", value):
            try:
                return now + timedelta(seconds=int(value))
            except (ValueError, OverflowError):
                return datetime.max.replace(tzinfo=UTC)
        try:
            parsed = parsedate_to_datetime(value)
            if parsed.tzinfo is not None:
                return max(now, parsed.astimezone(UTC))
        except (ValueError, TypeError, OverflowError):
            pass
    return now + timedelta(seconds=60)


def _raise_status(status: int, headers: Any) -> None:
    if status == 429:
        raise HuggingFaceError(
            "rate_limited", _retry_after(_header(headers, "Retry-After"))
        )
    if status in (401, 403):
        raise HuggingFaceError("access_denied")
    if status == 404:
        raise HuggingFaceError("upstream_not_found")
    if 500 <= status <= 599:
        raise HuggingFaceError("upstream_unavailable")
    raise HuggingFaceError("invalid_response")


# 仅允许回环地址的显式代理；不读任何环境变量。
#
# 本机 huggingface.co 直连不可达，必须经本地代理。这是对「禁环境代理」规则的
# 窄例外：代理必须显式传入，且只能是 127.0.0.1/localhost 回环地址，绝不继承
# HTTP(S)_PROXY 等环境变量，也绝不接受远端代理。
_LOOPBACK_HOSTS = ("127.0.0.1", "localhost", "::1")


def _loopback_proxy(proxy: str | None) -> dict[str, str]:
    """校验并返回 urllib 代理映射；任何非回环地址一律拒绝。"""
    if proxy is None:
        return {}
    try:
        parsed = urlsplit(proxy)
        ok = (
            parsed.scheme == "http"
            and parsed.hostname in _LOOPBACK_HOSTS
            and parsed.username is None
            and parsed.password is None
            and parsed.path in ("", "/")
            and not parsed.query
            and not parsed.fragment
        )
        if parsed.port is not None:
            ok = ok and 1 <= parsed.port <= 65535
    except ValueError:
        ok = False
    if not ok:
        raise HuggingFaceError("invalid_target")
    return {"http": proxy, "https": proxy}


def _open(
    request: Request, *, timeout: float, deadline: float, proxy: str | None = None
) -> Any:
    context = _ctx()
    interrupted = Event()

    @contextmanager
    def attribute_watchdog_timeout() -> Iterator[None]:
        try:
            yield
        except (OSError, HTTPException):
            if interrupted.is_set():
                raise TimeoutError from None
            raise
        if interrupted.is_set():
            raise TimeoutError

    class DeadlineResponse(HTTPResponse):
        def __init__(self, sock: socket, *args: Any, **kwargs: Any) -> None:
            super().__init__(sock, *args, **kwargs)

            def interrupt() -> None:
                interrupted.set()
                try:
                    sock.shutdown(SHUT_RDWR)
                except OSError:
                    pass

            # 连接建立后覆盖慢响应头与慢分块头；close 必须取消定时器。
            self._deadline_timer = Timer(max(0.0, deadline - monotonic()), interrupt)
            self._deadline_timer.daemon = True
            self._deadline_timer.start()

        def begin(self) -> None:
            # shutdown 可使响应头解析提前返回，也可引发读异常。
            with attribute_watchdog_timeout():
                super().begin()

        def read1(self, n: int = -1) -> bytes:
            with attribute_watchdog_timeout():
                return super().read1(n)

        def close(self) -> None:
            self._deadline_timer.cancel()
            super().close()

    class DeadlineConnection(HTTPSConnection):
        response_class = DeadlineResponse
        # Python 3.12 HTTPSConnection 的运行时字段未在 typeshed 中公开。
        _context: ssl.SSLContext
        _tunnel_host: str | None

        def _socket_timeout(self) -> float:
            remaining = deadline - monotonic()
            if remaining <= 0:
                raise TimeoutError
            return min(SOCKET_TIMEOUT, remaining)

        def connect(self) -> None:
            def interrupt() -> None:
                interrupted.set()
                if self.sock is not None:
                    try:
                        self.sock.shutdown(SHUT_RDWR)
                    except OSError:
                        pass

            timer = Timer(max(0.0, deadline - monotonic()), interrupt)
            timer.daemon = True
            timer.start()
            try:
                self.timeout = self._socket_timeout()
                # stdlib _tunnel 也使用 response_class；外层timer覆盖CONNECT发送。
                HTTPConnection.connect(self)
                if self.sock is None:
                    raise OSError("missing TLS socket")
                self.sock.settimeout(self._socket_timeout())
                server_hostname = self._tunnel_host or self.host
                # 先转移socket所有权，再握手，截止回调才能中断实际SSLSocket。
                tls_socket = self._context.wrap_socket(
                    self.sock,
                    server_hostname=server_hostname,
                    do_handshake_on_connect=False,
                )
                self.sock = tls_socket
                tls_socket.do_handshake()
                tls_socket.settimeout(self._socket_timeout())
            except (OSError, HTTPException):
                # 看门狗自身中断即为超时，不依赖稍后一次时钟比较的精度。
                if interrupted.is_set():
                    raise TimeoutError from None
                raise
            finally:
                timer.cancel()

    class DeadlineHTTPSHandler(HTTPSHandler):
        def https_open(self, req: Request) -> Any:
            return self.do_open(DeadlineConnection, req, context=context)

    handlers: list[Any] = [ProxyHandler(_loopback_proxy(proxy)), _NoRedirect()]
    handlers.append(DeadlineHTTPSHandler())
    return build_opener(*handlers).open(request, timeout=timeout)


def _fetch_response(request: Request, *, proxy: str | None, deadline: float) -> Any:
    """发请求并把 3xx/4xx/5xx 也作为响应对象返回，便于统一读取头。

    不能用 `with`：HTTPError 的 __exit__ 会重新抛出自身，
    导致 307 分支在离开 with 时变成异常而不是被处理。
    """
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise HuggingFaceError("request_timeout")
    try:
        response = _open(
            request,
            timeout=min(SOCKET_TIMEOUT, remaining),
            deadline=deadline,
            proxy=proxy,
        )
    except HTTPError as error:
        response = error
    if monotonic() >= deadline:
        response.close()
        raise HuggingFaceError("request_timeout")
    return response


def _read_bounded(response: Any, max_bytes: int, *, deadline: float) -> bytes:
    encoding = _header(response.headers, "Content-Encoding")
    if encoding is not None and encoding.strip().lower() != "identity":
        raise HuggingFaceError("invalid_response")
    transfer = _header(response.headers, "Transfer-Encoding")
    length = _header(response.headers, "Content-Length")
    if transfer is not None and (transfer.lower() != "chunked" or length is not None):
        raise HuggingFaceError("invalid_response")
    expected: int | None = None
    if length is not None:
        if not re.fullmatch(r"[0-9]+", length):
            raise HuggingFaceError("invalid_response")
        expected = int(length)
        if expected < 1 or expected > max_bytes:
            raise HuggingFaceError("invalid_response")
    chunks: list[bytes] = []
    size = 0
    while True:
        if monotonic() >= deadline:
            raise HuggingFaceError("request_timeout")
        chunk = response.read1(min(_CHUNK, max_bytes - size + 1))
        if monotonic() >= deadline:
            raise HuggingFaceError("request_timeout")
        if not chunk:
            break
        size += len(chunk)
        if size > max_bytes:
            raise HuggingFaceError("invalid_response")
        chunks.append(chunk)
    if not size or (expected is not None and size != expected):
        raise HuggingFaceError("invalid_response")
    return b"".join(chunks)


def _fetch_json(
    url: str,
    *,
    deadline: float,
    max_bytes: int = MAX_META_BYTES,
    proxy: str | None = None,
    data: bytes | None = None,
) -> Any:
    _validate_hf_url(url)
    request = Request(
        url,
        data=data,
        headers={"User-Agent": "KEICurator-HF/1.0", "Accept-Encoding": "identity"},
        method="GET" if data is None else "POST",
    )
    try:
        response = _fetch_response(request, proxy=proxy, deadline=deadline)
        try:
            status = response.status
            if status != 200:
                _raise_status(status, response.headers)
            body = _read_bounded(response, max_bytes, deadline=deadline)
        finally:
            response.close()
    except HuggingFaceError:
        raise
    except TimeoutError:
        raise HuggingFaceError("request_timeout") from None
    except URLError as error:
        raise HuggingFaceError(
            "request_timeout"
            if isinstance(error.reason, TimeoutError) or monotonic() >= deadline
            else "upstream_unavailable"
        ) from None
    except (OSError, HTTPException, ValueError):
        code = "request_timeout" if monotonic() >= deadline else "invalid_response"
        raise HuggingFaceError(code) from None
    try:
        data = json.loads(body)
    except ValueError:
        raise HuggingFaceError("invalid_response") from None
    if monotonic() >= deadline:
        raise HuggingFaceError("request_timeout")
    return data


@dataclass(frozen=True)
class Repository:
    repo_id: str
    commit_sha: str
    private: bool
    gated: bool
    license: str | None
    last_modified: datetime | None
    files: tuple[str, ...] = ()


def resolve_commit(
    repo_id: str,
    revision: str,
    *,
    proxy: str | None = None,
    deadline: float | None = None,
) -> Repository:
    """把可变分支解析成完整提交 SHA；不下载内容。"""
    deadline = monotonic() + TOTAL_TIMEOUT if deadline is None else deadline
    repo = _safe_repo(repo_id)
    rev = _safe_revision(revision)
    data = _fetch_json(
        _API_TEMPLATE.format(repo=repo, revision=quote(rev, safe="")),
        proxy=proxy,
        deadline=deadline,
    )
    if not isinstance(data, dict):
        raise HuggingFaceError("invalid_response")
    if data.get("private") is not False or data.get("gated") not in (False, None):
        raise HuggingFaceError("access_denied")
    sha = data.get("sha")
    if not isinstance(sha, str) or not _SHA_RE.fullmatch(sha):
        raise HuggingFaceError("invalid_response")
    if data.get("id") != repo:
        raise HuggingFaceError("invalid_response")
    tags = data.get("tags") or []
    license_name = None
    for tag in tags if isinstance(tags, list) else []:
        if isinstance(tag, str) and tag.startswith("license:"):
            license_name = tag.split(":", 1)[1][:100]
            break
    modified = data.get("lastModified")
    parsed_modified: datetime | None = None
    if isinstance(modified, str):
        try:
            candidate = datetime.fromisoformat(modified)
            if candidate.tzinfo is not None:
                parsed_modified = candidate.astimezone(UTC)
        except ValueError:
            parsed_modified = None
    siblings = data.get("siblings")
    files = ()
    if isinstance(siblings, list) and len(siblings) <= 64:
        files = tuple(
            sorted(
                item["rfilename"]
                for item in siblings
                if isinstance(item, dict)
                and isinstance(item.get("rfilename"), str)
                and len(item["rfilename"]) <= 500
                and all(_safe_component(part) for part in item["rfilename"].split("/"))
            )
        )
    return Repository(
        repo,
        sha,
        bool(data["private"]),
        bool(data.get("gated") or False),
        license_name,
        parsed_modified,
        files,
    )


def check_file(
    repo_id: str,
    path: str,
    commit_sha: str,
    *,
    proxy: str | None = None,
    deadline: float | None = None,
) -> int:
    """确认目标文件存在于该固定提交并返回其大小；不枚举整库。"""
    deadline = monotonic() + TOTAL_TIMEOUT if deadline is None else deadline
    repo = _safe_repo(repo_id)
    rel = _safe_path(path)
    if not _SHA_RE.fullmatch(commit_sha):
        raise HuggingFaceError("invalid_target")
    # 官方paths-info只查询这一文件，避免根目录/分页遗漏子目录目标。
    tree = _fetch_json(
        _FILE_INFO_TEMPLATE.format(repo=repo, sha=commit_sha),
        data=urlencode({"paths": rel, "expand": "false"}).encode("ascii"),
        proxy=proxy,
        deadline=deadline,
    )
    if not isinstance(tree, list):
        raise HuggingFaceError("invalid_response")
    for entry in tree:
        if not isinstance(entry, dict):
            raise HuggingFaceError("invalid_response")
        if entry.get("path") == rel:
            if entry.get("type") != "file":
                raise HuggingFaceError("invalid_target")
            size = entry.get("size")
            if not isinstance(size, int) or size < 1:
                raise HuggingFaceError("invalid_response")
            # 预算在发现阶段就拒绝，不等到下载时才失败。
            if size > MAX_FILE_BYTES:
                raise HuggingFaceError("file_too_large")
            return size
    raise HuggingFaceError("upstream_not_found")


def _resolve_url(repo_id: str, path: str, commit_sha: str) -> str:
    return _RESOLVE_TEMPLATE.format(repo=repo_id, sha=commit_sha, path=path)


def snapshot_matches(
    snapshot: HttpSnapshot,
    *,
    repo_id: str,
    path: str,
    commit_sha: str,
) -> bool:
    """已固定的 HF 快照是否仍指向同一个仓库/路径/SHA。

    `requested_url` 必须是规范 resolve 地址；`final_url` 可以是该地址本身，
    也可以是同仓库同 SHA 同路径的 resolve-cache 地址（带 etag 查询）。
    """
    if not _SHA_RE.fullmatch(commit_sha):
        return False
    expected = _resolve_url(repo_id, path, commit_sha)
    if snapshot.requested_url != expected:
        return False
    if snapshot.filename != path.rsplit("/", 1)[-1]:
        return False
    final = snapshot.final_url
    if final == expected:
        return True
    return _is_allowed_jump(expected, final, repo_id, path, commit_sha)


def _is_allowed_jump(
    original: str, target: str, repo_id: str, path: str, commit_sha: str
) -> bool:
    """只允许跳到同仓库、同 SHA、同路径的 resolve-cache。

    Hugging Face 对 Xet 存储的新文件会 302 跳到外部 CDN（如 us.aws.cdn.hf.co）
    并去掉 X-Repo-Commit。跨 host 即视为不受控目标并拒绝：本步只支持经
    huggingface.co 自身 resolve-cache 提供的小文件，不把内容源交给第三方域名。
    """
    try:
        parsed = urlsplit(target)
    except ValueError:
        return False
    expected_prefix = f"/api/resolve-cache/datasets/{repo_id}/{commit_sha}/{path}"
    return (
        parsed.scheme == "https"
        and parsed.hostname == _HF_HOST
        and parsed.port in (None, 443)
        and parsed.username is None
        and parsed.password is None
        and parsed.fragment == ""
        and parsed.path == expected_prefix
    )


def fetch_file(
    repo_id: str,
    path: str,
    commit_sha: str,
    *,
    max_bytes: int = MAX_FILE_BYTES,
    proxy: str | None = None,
    deadline: float | None = None,
) -> HFResult:
    """按固定 SHA 完整取得单个文件；不缓存、不重试、不写磁盘。"""
    deadline = monotonic() + TOTAL_TIMEOUT if deadline is None else deadline
    repo = _safe_repo(repo_id)
    rel = _safe_path(path)
    if not _SHA_RE.fullmatch(commit_sha):
        raise HuggingFaceError("invalid_target")
    if not 1 <= max_bytes <= MAX_FILE_BYTES:
        raise HuggingFaceError("invalid_response")

    url = _resolve_url(repo, rel, commit_sha)
    _validate_hf_url(url)
    jumped = False
    request = Request(
        url,
        headers={"User-Agent": "KEICurator-HF/1.0", "Accept-Encoding": "identity"},
        method="GET",
    )
    try:
        response = _fetch_response(request, proxy=proxy, deadline=deadline)
        try:
            status = response.status
            if status in (301, 302, 303, 307, 308):
                location = _header(response.headers, "Location", max_length=2000)
                if not location or jumped:
                    raise HuggingFaceError("unsafe_redirect")
                target = urljoin(url, location)
                if not _is_allowed_jump(url, target, repo, rel, commit_sha):
                    raise HuggingFaceError("unsafe_redirect")
                jumped = True
                second = Request(
                    target,
                    headers={
                        "User-Agent": "KEICurator-HF/1.0",
                        "Accept-Encoding": "identity",
                    },
                    method="GET",
                )
                resp2 = _fetch_response(second, proxy=proxy, deadline=deadline)
                try:
                    if resp2.status != 200:
                        _raise_status(resp2.status, resp2.headers)
                    return _finish(
                        resp2,
                        commit_sha,
                        repo,
                        rel,
                        max_bytes,
                        target,
                        deadline=deadline,
                    )
                finally:
                    resp2.close()
            if status != 200:
                _raise_status(status, response.headers)
            return _finish(
                response, commit_sha, repo, rel, max_bytes, url, deadline=deadline
            )
        finally:
            response.close()
    except HuggingFaceError:
        raise
    except TimeoutError:
        raise HuggingFaceError("request_timeout") from None
    except URLError as error:
        raise HuggingFaceError(
            "request_timeout"
            if isinstance(error.reason, TimeoutError) or monotonic() >= deadline
            else "upstream_unavailable"
        ) from None
    except (OSError, HTTPException, ValueError):
        code = "request_timeout" if monotonic() >= deadline else "invalid_response"
        raise HuggingFaceError(code) from None


def _finish(
    response: Any,
    commit_sha: str,
    repo: str,
    path: str,
    max_bytes: int,
    final_url: str,
    *,
    deadline: float,
) -> HFResult:
    repo_commit = _header(response.headers, "X-Repo-Commit", max_length=64)
    if repo_commit is None or repo_commit != commit_sha:
        raise HuggingFaceError("invalid_response")
    content = _read_bounded(response, max_bytes, deadline=deadline)
    digest = hashlib.sha256(content).hexdigest()
    media_type = (
        _header(response.headers, "Content-Type", max_length=200)
        or "application/octet-stream"
    )
    snapshot = HttpSnapshot(
        requested_url=_resolve_url(repo, path, commit_sha),
        final_url=final_url,
        filename=path.rsplit("/", 1)[-1],
        content_sha256=digest,
        byte_size=len(content),
        media_type=media_type,
        etag=_header(response.headers, "ETag"),
        last_modified=_header(response.headers, "Last-Modified"),
        fetched_at=datetime.now(UTC),
        status=200,
    )
    if monotonic() >= deadline:
        raise HuggingFaceError("request_timeout")
    return HFResult(content, snapshot, None, commit_sha)
