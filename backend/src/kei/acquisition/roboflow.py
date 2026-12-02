"""固定版本 REST 检查与受限导出。签名 URL 仅在本次请求调用栈内使用。"""

import io
import ipaddress
import json
import math
import re
import socket
import ssl
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from datetime import UTC, datetime
from functools import cache
from http.client import HTTPConnection, HTTPException, HTTPResponse
from pathlib import Path
from threading import Event, Timer
from time import monotonic, sleep
from typing import Any, BinaryIO
from urllib.parse import SplitResult, unquote, urljoin, urlsplit

from kei.acquisition.official import _retry_after
from kei.contracts.subscriptions import (
    CheckResult,
    DiscoveredVersion,
    RoboflowExportState,
    RoboflowMetadata,
    RoboflowOperation,
    RoboflowSnapshot,
    RoboflowTarget,
)

API_HOST = "api.roboflow.com"
APP_HOST = "app.roboflow.com"
STORAGE_HOST = "storage.googleapis.com"
STORAGE_BUCKET = "roboflow-platform-regional-exports"
CHECK_SECONDS = 45
EXPORT_SECONDS = 180
API_SECONDS = 10
DOWNLOAD_SECONDS = 45
MAX_API_REQUESTS = 24
MAX_DOWNLOADS = 2
MAX_METADATA = 1024**2
MAX_EXPORT = 10 * 1024**2
REDIRECTS = {301, 302, 303, 307, 308}
PREPROCESSING = {"resize", "auto-orient", "grayscale", "crop", "contrast"}
AUGMENTATION = {
    "image",
    "rotate",
    "blur",
    "brightness",
    "flip",
    "crop",
    "exposure",
    "noise",
    "shear",
    "saturation",
    "hue",
}
TRANSIENT = {"upstream_unavailable", "request_timeout"}

ERRORS = {
    "credential_unavailable": "Roboflow 管理凭据未配置。",
    "unsupported_format": "Roboflow 拒绝该版本的导出格式。",
    "export_link_expired": "Roboflow 导出链接已失效，刷新预算耗尽。",
    "invalid_package": "Roboflow 导出包未通过完整性、布局或资源检查。",
    "package_inspector_unavailable": "离线标注包检查环境不可用。",
}


class RoboflowError(Exception):
    def __init__(self, code: str, retry_not_before: datetime | None = None) -> None:
        super().__init__(code)
        self.code = code
        self.retry_not_before = retry_not_before


def _remaining(deadline: float) -> float:
    remaining = deadline - monotonic()
    if remaining <= 0:
        raise RoboflowError("request_timeout")
    return remaining


@cache
def _tls_context() -> ssl.SSLContext:
    return ssl.create_default_context()


def _public_address(address: str) -> bool:
    ip = ipaddress.ip_address(address)
    if isinstance(ip, ipaddress.IPv6Address) and ip.ipv4_mapped:
        ip = ip.ipv4_mapped
    return ip.is_global and not (
        ip.is_multicast or ip.is_reserved or ip.is_loopback or ip.is_link_local
    )


def _connect(host: str, deadline: float) -> socket.socket:
    # 校验后直接连接同一数字地址，不让 HTTP/TLS 库再解析一次主机名。
    addresses = socket.getaddrinfo(host, 443, type=socket.SOCK_STREAM)
    if not addresses or any(
        not _public_address(str(entry[4][0])) for entry in addresses
    ):
        raise RoboflowError("unsafe_redirect")
    for family, socktype, protocol, _, address in addresses:
        timeout = min(3.0, _remaining(deadline))
        sock = socket.socket(family, socktype, protocol)
        try:
            sock.settimeout(timeout)
            sock.connect(address)
        except OSError:
            sock.close()
        else:
            return sock
    _remaining(deadline)
    raise RoboflowError("upstream_unavailable")


@contextmanager
def _response(
    host: str, path: str, deadline: float, *, key: str | None = None
) -> Iterator[HTTPResponse]:
    if key is not None and host != API_HOST:
        raise RoboflowError("unsafe_redirect")
    headers = {
        "Host": host,
        "Accept-Encoding": "identity",
        "Accept": "application/json" if key is not None else "application/zip",
        "Connection": "close",
    }
    if key is not None:
        headers["Authorization"] = f"Bearer {key}"
    conn = HTTPConnection(host, 443)
    expired = Event()
    try:
        with _connect(host, deadline) as raw:
            raw.settimeout(_remaining(deadline))
            with _tls_context().wrap_socket(
                raw, server_hostname=host, do_handshake_on_connect=False
            ) as tls:

                def interrupt() -> None:
                    expired.set()
                    try:
                        tls.shutdown(socket.SHUT_RDWR)
                    except OSError:
                        pass

                timer = Timer(_remaining(deadline), interrupt)
                timer.daemon = True
                timer.start()
                try:
                    tls.do_handshake()
                    conn.sock = tls
                    conn.request("GET", path, headers=headers)
                    with conn.getresponse() as response:
                        _remaining(deadline)
                        yield response
                        _remaining(deadline)
                finally:
                    timer.cancel()
    except (OSError, HTTPException) as error:
        if (
            expired.is_set()
            or monotonic() >= deadline
            or isinstance(error, TimeoutError)
        ):
            raise RoboflowError("request_timeout") from None
        if isinstance(error, ssl.SSLError):
            raise RoboflowError("access_denied") from None
        if isinstance(error, HTTPException):
            raise RoboflowError("invalid_response") from None
        raise RoboflowError("upstream_unavailable") from None
    finally:
        conn.close()


def _header(response: HTTPResponse, name: str, limit: int = 500) -> str | None:
    values = response.headers.get_all(name, [])
    if not values:
        return None
    if (
        len(values) != 1
        or len(values[0]) > limit
        or re.search(r"[\x00-\x1f\x7f]", values[0])
    ):
        raise RoboflowError("invalid_response")
    return str(values[0]).strip()


def _copy_body(
    response: HTTPResponse,
    dest: BinaryIO,
    limit: int,
    deadline: float,
    *,
    allow_empty: bool = False,
) -> None:
    encoding = _header(response, "Content-Encoding")
    length = _header(response, "Content-Length", 20)
    transfer = _header(response, "Transfer-Encoding")
    if (
        (encoding is not None and encoding.lower() != "identity")
        or (
            transfer is not None
            and (transfer.lower() != "chunked" or length is not None)
        )
        or (length is not None and not re.fullmatch(r"[0-9]+", length))
    ):
        raise RoboflowError("invalid_response")
    expected = int(length) if length is not None else None
    if expected is not None and expected > limit:
        raise RoboflowError("file_too_large")
    size = 0
    while True:
        _remaining(deadline)
        chunk = response.read1(min(64 * 1024, limit - size + 1))
        _remaining(deadline)
        if not chunk:
            break
        size += len(chunk)
        if size > limit:
            raise RoboflowError("file_too_large")
        dest.write(chunk)
    if (not allow_empty and size == 0) or (expected is not None and size != expected):
        raise RoboflowError("invalid_response")


def _status(response: HTTPResponse, *, export: bool = False) -> RoboflowError:
    if response.status == 429:
        return RoboflowError(
            "rate_limited", _retry_after(_header(response, "Retry-After"))
        )
    if response.status in (401, 402, 403):
        return RoboflowError("access_denied")
    if response.status == 404:
        return RoboflowError("upstream_not_found")
    if export and response.status in (400, 415, 422):
        return RoboflowError("unsupported_format")
    if 500 <= response.status <= 599:
        return RoboflowError("upstream_unavailable")
    if response.status in REDIRECTS:
        return RoboflowError("unsafe_redirect")
    return RoboflowError("invalid_response")


def _api(
    path: str, key: str, deadline: float, *, export: bool = False
) -> tuple[int, dict[str, Any], str | None]:
    deadline = min(deadline, monotonic() + API_SECONDS)
    with _response(API_HOST, path, deadline, key=key) as response:
        pending = export and response.status == 202
        if response.status != 200 and not pending:
            raise _status(response, export=export)
        body = io.BytesIO()
        _copy_body(response, body, MAX_METADATA, deadline, allow_empty=pending)
        try:
            data = json.loads(body.getvalue() or b"{}")
        except (UnicodeError, ValueError, RecursionError):
            raise RoboflowError("invalid_response") from None
        if not isinstance(data, dict):
            raise RoboflowError("invalid_response")
        retry = _header(response, "Retry-After") if export else None
        return response.status, data, retry


def _operations(value: object, permitted: set[str]) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise RoboflowError("invalid_response")
    kept: dict[str, Any] = {}
    for name in permitted.intersection(value):
        operation = value[name]
        if not isinstance(operation, dict):
            # 部分版本直接用布尔值表示操作是否启用。
            if type(operation) is bool:
                kept[name] = {"enabled": operation}
                continue
            raise RoboflowError("invalid_response")
        fields: dict[str, Any] = {}
        for field in RoboflowOperation.model_fields.keys() & operation.keys():
            setting = operation[field]
            if (
                isinstance(setting, str)
                and field != "format"
                and re.fullmatch(r"-?[0-9]{1,6}(?:\.[0-9]{1,6})?", setting)
            ):
                setting = float(setting) if "." in setting else int(setting)
            try:
                parsed = RoboflowOperation.model_validate({field: setting})
            except ValueError:
                # 未知取值不进入快照，不转存上游原始字符串。
                continue
            fields.update(parsed.model_dump(exclude_none=True))
        kept[name] = fields
    return kept


def discover(target: RoboflowTarget, key: str) -> CheckResult:
    result, _ = inspect_project(target, key)
    return result


def inspect_project(
    target: RoboflowTarget, key: str, *, deadline: float | None = None
) -> tuple[CheckResult, str | None]:
    identity = f"{target.workspace}/{target.project}"
    budget = monotonic() + CHECK_SECONDS
    deadline = budget if deadline is None else min(budget, deadline)
    _, data, _ = _api(f"/{identity}", key, deadline)
    project, versions = data.get("project"), data.get("versions")
    if (
        not isinstance(project, dict)
        or project.get("id") != identity
        or not isinstance(versions, list)
        or data.get("has_more")
        or data.get("next")
        or data.get("next_cursor")
        or ("total_versions" in data and data["total_versions"] != len(versions))
    ):
        raise RoboflowError("invalid_response")
    if project.get("type") != "object-detection":
        raise RoboflowError("unsupported_format")
    if len(versions) > 100:
        raise RoboflowError("invalid_result")
    classes = project.get("classes", {})
    if not isinstance(classes, dict) or len(classes) > 100:
        raise RoboflowError("invalid_response")
    found = []
    observed = datetime.now(UTC)
    for row in versions:
        _remaining(deadline)
        if not isinstance(row, dict) or not isinstance(row.get("id"), str):
            raise RoboflowError("invalid_response")
        match = re.fullmatch(re.escape(identity) + r"/([1-9][0-9]{0,8})", row["id"])
        if match is None:
            raise RoboflowError("invalid_response")
        try:
            metadata = RoboflowMetadata.model_validate(
                {
                    "images": row.get("images"),
                    "splits": row.get("splits", {}),
                    "project_classes": classes,
                    "preprocessing": _operations(
                        row.get("preprocessing", {}), PREPROCESSING
                    ),
                    "augmentation": _operations(
                        row.get("augmentation", {}), AUGMENTATION
                    ),
                }
            )
            snapshot = RoboflowSnapshot(
                kind="roboflow",
                workspace=target.workspace,
                project=target.project,
                version=int(match[1]),
                format=target.export_format,
                observed_at=observed,
                metadata=metadata,
            )
            if key in snapshot.model_dump_json():
                raise ValueError("metadata")
            created = row.get("created")
            upstream_at = (
                datetime.fromtimestamp(created, UTC)
                if isinstance(created, (int, float))
                and not isinstance(created, bool)
                and math.isfinite(created)
                and 0 <= created <= 253402300799
                else None
            )
            found.append(
                DiscoveredVersion(
                    revision=snapshot.revision,
                    representation=snapshot.format,
                    upstream_updated_at=upstream_at,
                    snapshot=snapshot,
                )
            )
        except (ValueError, OverflowError, OSError):
            raise RoboflowError("invalid_response") from None
    found.sort(key=lambda v: int(v.revision.rsplit("-", 1)[1]))
    checkpoint = ",".join(v.revision.removeprefix("rf-version-") for v in found)
    license_name = project.get("license")
    if (
        not isinstance(license_name, str)
        or len(license_name) > 200
        or not license_name.isprintable()
        or key in license_name
    ):
        license_name = None
    return CheckResult(versions=found, checkpoint=checkpoint or None), license_name


def _download_url(link: str, key: str) -> SplitResult:
    try:
        url = urlsplit(link)
        decoded = unquote(url.path)
        invalid = (
            len(link) > 8192
            or re.search(r"[^\x21-\x7e]|[\\#]", link)
            or url.scheme != "https"
            or url.netloc not in (url.hostname, f"{url.hostname}:443")
            or key in unquote(link)
            or len(decoded) > 2048
            or not re.fullmatch(r"/[A-Za-z0-9._/-]+", decoded)
            or any(part in ("", ".", "..") for part in decoded[1:].split("/"))
        )
    except (ValueError, UnicodeError):
        raise RoboflowError("unsafe_redirect") from None
    if invalid or not (
        (url.hostname == APP_HOST and re.fullmatch(r"/ds/[A-Za-z0-9_-]+", url.path))
        or (
            url.hostname == STORAGE_HOST
            and url.path.startswith(f"/{STORAGE_BUCKET}/")
            and url.path.endswith(".zip")
        )
    ):
        raise RoboflowError("unsafe_redirect")
    return url


def _download(
    link: str, key: str, output: Path, deadline: float, max_bytes: int
) -> None:
    deadline = min(deadline, monotonic() + DOWNLOAD_SECONDS)
    for hop in range(4):
        url = _download_url(link, key)
        assert url.hostname is not None
        path = url.path + ("?" + url.query if url.query else "")
        with _response(url.hostname, path, deadline) as response:
            if response.status in REDIRECTS:
                location = _header(response, "Location", 8192)
                if not location or hop == 3:
                    raise RoboflowError("unsafe_redirect")
                try:
                    link = urljoin(link, location)
                except ValueError:
                    raise RoboflowError("unsafe_redirect") from None
                continue
            if response.status in (401, 403, 404, 410):
                raise RoboflowError("export_link_expired")
            if response.status != 200:
                raise _status(response)
            with output.open("xb") as dest:
                _copy_body(response, dest, max_bytes, deadline)
            return


def fetch_export(
    snapshot: RoboflowSnapshot,
    key: str,
    folder: Path,
    max_bytes: int,
    initial: RoboflowExportState,
    save: Callable[[RoboflowExportState], None],
) -> Path:
    deadline = monotonic() + (initial.deadline - datetime.now(UTC)).total_seconds()
    state = initial
    transient_retries = 0

    def persist(**updates: Any) -> None:
        nonlocal state
        state = state.model_copy(update=updates)
        save(state)

    def wait_for(
        retry: datetime | None = None,
        *,
        code: str = "rate_limited",
        progress: float | None = None,
    ) -> None:
        if retry is not None:
            persist(phase="waiting", retry_not_before=retry, progress=progress)
        seconds = (
            2.0
            if retry is None
            else max(2.0, (retry - datetime.now(UTC)).total_seconds())
        )
        if (
            seconds > 15
            or seconds >= deadline - monotonic()
            or state.api_requests >= MAX_API_REQUESTS
        ):
            raise RoboflowError(code if retry is not None else "request_timeout", retry)
        if retry is None:
            persist(phase="waiting", progress=progress)
        sleep(seconds)

    identity = f"{snapshot.workspace}/{snapshot.project}"
    endpoint = f"/{identity}/{snapshot.version}/{snapshot.format}"
    while state.api_requests < MAX_API_REQUESTS:
        _remaining(deadline)
        persist(
            phase="waiting", api_requests=state.api_requests + 1, retry_not_before=None
        )
        try:
            status, data, retry_after = _api(endpoint, key, deadline, export=True)
            if status == 202 or (data.get("ready") is False and "export" not in data):
                value = data.get("progress")
                if value is not None and (
                    type(value) not in (float, int) or not 0 <= value <= 1
                ):
                    raise RoboflowError("invalid_response")
                wait_for(
                    _retry_after(retry_after) if retry_after is not None else None,
                    progress=value,
                )
                continue
            version, export = data.get("version"), data.get("export")
            if (
                not isinstance(version, dict)
                or version.get("id") != f"{identity}/{snapshot.version}"
                or not isinstance(export, dict)
                or export.get("format") != snapshot.format
                or not isinstance(export.get("link"), str)
            ):
                raise RoboflowError("invalid_response")
            persist(phase="downloading", downloads=state.downloads + 1, progress=1.0)
            output = folder / f"export-{state.downloads}.zip"
            _download(export["link"], key, output, deadline, min(max_bytes, MAX_EXPORT))
            return output
        except RoboflowError as error:
            if state.phase == "downloading" and state.downloads >= MAX_DOWNLOADS:
                if error.retry_not_before is not None:
                    persist(retry_not_before=error.retry_not_before)
                raise
            if error.code == "rate_limited" and error.retry_not_before is not None:
                if state.retry_not_before == error.retry_not_before:
                    raise
                wait_for(error.retry_not_before)
            elif error.code == "export_link_expired":
                continue
            elif error.code in TRANSIENT and transient_retries < 2:
                transient_retries += 1
                wait_for()
            else:
                raise
    raise RoboflowError("request_timeout")
