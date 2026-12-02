"""两个已核实官方资源的有界、无条件 HTTPS 快照传输。"""

import hashlib
import json
import re
import ssl
from dataclasses import dataclass
from datetime import UTC, date, datetime, timedelta
from email.message import Message
from email.utils import parsedate_to_datetime
from http.client import HTTPException, HTTPResponse, HTTPSConnection
from socket import SHUT_RDWR, socket
from threading import Timer
from time import monotonic
from typing import Any, Literal, cast
from urllib.error import HTTPError, URLError
from urllib.parse import urljoin, urlsplit
from urllib.request import (
    HTTPRedirectHandler,
    HTTPSHandler,
    ProxyHandler,
    Request,
    build_opener,
)

from kei.contracts.subscriptions import HttpSnapshot

_MAX_BYTES = 10 * 1024 * 1024
_SOCKET_TIMEOUT = 10.0
_TOTAL_TIMEOUT = 45.0
_CHUNK_SIZE = 64 * 1024
_ORIGIN = "https://www.gov.uk/government/statistics/business-population-estimates-2025"


@dataclass(frozen=True)
class OfficialCoverage:
    title: str
    publisher: str
    keywords: tuple[str, ...]
    coverage: str
    license_name: str
    published_on: date
    quality_risks: tuple[str, ...]
    cost: str


@dataclass(frozen=True)
class OfficialResource:
    key: str
    origin_url: str
    url: str
    filename: str
    asset_kind: Literal["text", "table"]
    allowed_hosts: tuple[str, ...]
    max_bytes: int = _MAX_BYTES
    investigation: OfficialCoverage | None = None


_BPE_KEYWORDS = (
    "business population estimates",
    "bpe",
    "英国企业人口",
    "英国企业数量",
    "英国企业统计",
    "英国商业人口",
)
_BPE_PUBLISHER = "UK Department for Business and Trade"
_BPE_LICENSE = "Open Government Licence v3.0"
_BPE_PUBLISHED = date(2025, 10, 2)
_BPE_COST = "公开，无 API 费用。仅允许受控目录中的 HTTPS 资源。"


RESOURCES: dict[str, OfficialResource] = {
    "bpe-2025-summary": OfficialResource(
        key="bpe-2025-summary",
        origin_url=_ORIGIN,
        url=(
            "https://www.gov.uk/api/content/government/statistics/"
            "business-population-estimates-2025/"
            "business-population-estimates-for-the-uk-and-regions-2025"
            "-statistical-release"
        ),
        filename="business-population-estimates-2025.json",
        asset_kind="text",
        allowed_hosts=("www.gov.uk",),
        investigation=OfficialCoverage(
            title="英国 2025 企业人口估计统计摘要",
            publisher=_BPE_PUBLISHER,
            keywords=_BPE_KEYWORDS,
            coverage="英国及各地区 2025 年年初私营企业数量和统计方法。",
            license_name=_BPE_LICENSE,
            published_on=_BPE_PUBLISHED,
            quality_risks=("年度统计仍在开发中，与其他机构统计的口径可能不同。",),
            cost=_BPE_COST,
        ),
    ),
    "bpe-2025-table": OfficialResource(
        key="bpe-2025-table",
        origin_url=_ORIGIN,
        url=(
            "https://assets.publishing.service.gov.uk/media/"
            "68dbccc9c487360cc70c9f4e/BPE_2025_detailed_tables.xlsx"
        ),
        filename="BPE_2025_detailed_tables.xlsx",
        asset_kind="table",
        allowed_hosts=("assets.publishing.service.gov.uk",),
        investigation=OfficialCoverage(
            title="英国 2025 企业人口估计明细表",
            publisher=_BPE_PUBLISHER,
            keywords=_BPE_KEYWORDS,
            coverage=(
                "英国及各地区 2025 年年初私营企业，含规模、法律形式、行业和地理划分。"
            ),
            license_name=_BPE_LICENSE,
            published_on=_BPE_PUBLISHED,
            quality_risks=("年度统计仍在开发中。XLSX 需确认工作表、统计口径和源行。",),
            cost=_BPE_COST,
        ),
    ),
}


class OfficialHTTPError(Exception):
    def __init__(self, code: str, retry_not_before: datetime | None = None) -> None:
        self.code = code
        self.retry_not_before = retry_not_before
        super().__init__(code)


@dataclass(frozen=True)
class HTTPResult:
    content: bytes
    snapshot: HttpSnapshot
    upstream_updated_at: datetime | None


def _validate_url(url: str, resource: OfficialResource) -> None:
    try:
        parsed = urlsplit(url)
        safe = (
            len(url) <= 1000
            and not re.search(r"[\x00-\x20\x7f\\]", url)
            and parsed.scheme == "https"
            and parsed.hostname in resource.allowed_hosts
            and parsed.port in (None, 443)
            and parsed.username is None
            and parsed.password is None
            and not parsed.query
            and not parsed.fragment
            and "?" not in url
            and "#" not in url
        )
    except ValueError:
        safe = False
    if not safe:
        raise OfficialHTTPError("unsafe_redirect")


class _NoRedirect(HTTPRedirectHandler):
    def redirect_request(
        self,
        req: Request,
        fp: Any,
        code: int,
        msg: str,
        headers: Message,
        newurl: str,
    ) -> None:
        return None


def _open(request: Request, *, timeout: float, deadline: float) -> HTTPResponse:
    """隔离的测试边界；生产只创建无代理、无自动跳转的 TLS opener。"""
    tls_context = ssl.create_default_context()
    tls_context.set_alpn_protocols(["http/1.1"])

    class DeadlineResponse(HTTPResponse):
        def __init__(self, sock: socket, *args: Any, **kwargs: Any) -> None:
            super().__init__(sock, *args, **kwargs)

            def interrupt() -> None:
                try:
                    sock.shutdown(SHUT_RDWR)
                except OSError:
                    pass

            # read1 自身不能打断慢响应头或慢分块头，故在连接建立后设总截止。
            self._deadline_timer = Timer(max(0.0, deadline - monotonic()), interrupt)
            self._deadline_timer.daemon = True
            self._deadline_timer.start()

        def close(self) -> None:
            self._deadline_timer.cancel()
            super().close()

    class DeadlineConnection(HTTPSConnection):
        response_class = DeadlineResponse

    class DeadlineHTTPSHandler(HTTPSHandler):
        def https_open(self, req: Request) -> Any:
            return self.do_open(DeadlineConnection, req, context=tls_context)

    opener = build_opener(ProxyHandler({}), _NoRedirect(), DeadlineHTTPSHandler())
    return cast(HTTPResponse, opener.open(request, timeout=timeout))


def _date(value: str | None) -> datetime | None:
    if value is None:
        return None
    try:
        result = parsedate_to_datetime(value)
        return result.astimezone(UTC) if result.tzinfo is not None else None
    except (ValueError, TypeError, OverflowError):
        return None


def _retry_after(value: str | None) -> datetime:
    now = datetime.now(UTC)
    if value is not None:
        value = value.strip()
        if re.fullmatch(r"[0-9]+", value):
            try:
                return now + timedelta(seconds=int(value))
            except (ValueError, OverflowError):
                # 有效但超出 datetime 表示范围的冷却不能被缩成默认 60 秒。
                return datetime.max.replace(tzinfo=UTC)
        parsed = _date(value)
        if parsed is not None:
            return max(now, parsed)
    return now + timedelta(seconds=60)


def _header(headers: Message, name: str, *, max_length: int = 500) -> str | None:
    values = headers.get_all(name, [])
    if not values:
        return None
    if len(values) != 1:
        raise OfficialHTTPError("invalid_response")
    value = str(values[0])
    if len(value) > max_length or re.search(r"[\x00-\x1f\x7f]", value):
        raise OfficialHTTPError("invalid_response")
    return value


def _raise_status(status: int, headers: Message) -> None:
    if status == 429:
        raise OfficialHTTPError(
            "rate_limited", _retry_after(_header(headers, "Retry-After"))
        )
    if status in (401, 403):
        raise OfficialHTTPError("access_denied")
    if status == 404:
        raise OfficialHTTPError("upstream_not_found")
    if 500 <= status <= 599:
        raise OfficialHTTPError("upstream_unavailable")
    raise OfficialHTTPError("invalid_response")


def _read(
    response: HTTPResponse | HTTPError,
    resource: OfficialResource,
    *,
    deadline: float,
) -> bytes:
    encoding = _header(response.headers, "Content-Encoding")
    if encoding is not None and encoding.strip().lower() != "identity":
        raise OfficialHTTPError("invalid_response")
    transfer = _header(response.headers, "Transfer-Encoding")
    length = _header(response.headers, "Content-Length")
    if transfer is not None and (transfer.lower() != "chunked" or length is not None):
        raise OfficialHTTPError("invalid_response")
    expected: int | None = None
    if length is not None:
        if not re.fullmatch(r"[0-9]+", length):
            raise OfficialHTTPError("invalid_response")
        expected = int(length)
        if expected < 1 or expected > resource.max_bytes:
            raise OfficialHTTPError("invalid_response")
    chunks: list[bytes] = []
    size = 0
    while True:
        if monotonic() >= deadline:
            raise OfficialHTTPError("request_timeout")
        chunk = response.read1(min(_CHUNK_SIZE, resource.max_bytes - size + 1))
        if not chunk:
            break
        size += len(chunk)
        if size > resource.max_bytes:
            raise OfficialHTTPError("invalid_response")
        chunks.append(chunk)
    if not size or (expected is not None and size != expected):
        raise OfficialHTTPError("invalid_response")
    return b"".join(chunks)


def fetch(resource: OfficialResource) -> HTTPResult:
    """完整取得一个受控表示；不缓存、不重试、不写磁盘。"""
    if resource.max_bytes < 1 or resource.max_bytes > _MAX_BYTES:
        raise OfficialHTTPError("invalid_response")
    deadline = monotonic() + _TOTAL_TIMEOUT
    current_url = resource.url
    for redirects in range(4):
        _validate_url(current_url, resource)
        remaining = deadline - monotonic()
        if remaining <= 0:
            raise OfficialHTTPError("request_timeout")
        request = Request(
            current_url,
            headers={
                "User-Agent": "KEICurator-OfficialAcquisition/1.0",
                "Accept-Encoding": "identity",
            },
            method="GET",
        )
        try:
            try:
                response: HTTPResponse | HTTPError = _open(
                    request, timeout=min(_SOCKET_TIMEOUT, remaining), deadline=deadline
                )
            except HTTPError as error:
                response = error
            with response:
                status = response.status
                if not isinstance(status, int):
                    raise OfficialHTTPError("invalid_response")
                if status in (301, 302, 303, 307, 308):
                    location = _header(response.headers, "Location", max_length=1000)
                    if not location or redirects == 3:
                        raise OfficialHTTPError("unsafe_redirect")
                    current_url = urljoin(current_url, location)
                    _validate_url(current_url, resource)
                    continue
                if status != 200:
                    _raise_status(status, response.headers)
                media_type = _header(response.headers, "Content-Type", max_length=200)
                expected_mime = (
                    {"application/json"}
                    if resource.asset_kind == "text"
                    else {
                        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet"
                    }
                )
                if media_type is None or media_type.split(";", 1)[0].lower() not in (
                    expected_mime
                ):
                    raise OfficialHTTPError("invalid_response")
                etag = _header(response.headers, "ETag")
                last_modified = _header(response.headers, "Last-Modified")
                content = _read(response, resource, deadline=deadline)
                upstream_updated_at = _date(last_modified)
                if resource.asset_kind == "text":
                    data = json.loads(content)
                    if (
                        not isinstance(data, dict)
                        or data.get("document_type") != "html_publication"
                        or not isinstance(data.get("details"), dict)
                        or not isinstance(data["details"].get("body"), str)
                        or not data["details"]["body"].strip()
                    ):
                        raise OfficialHTTPError("invalid_response")
                    updated = data.get("updated_at")
                    if updated is not None:
                        if not isinstance(updated, str):
                            raise OfficialHTTPError("invalid_response")
                        upstream_updated_at = datetime.fromisoformat(updated)
                        if upstream_updated_at.tzinfo is None:
                            raise OfficialHTTPError("invalid_response")
                        upstream_updated_at = upstream_updated_at.astimezone(UTC)
                if monotonic() >= deadline:
                    raise OfficialHTTPError("request_timeout")
                snapshot = HttpSnapshot(
                    requested_url=resource.url,
                    final_url=current_url,
                    filename=resource.filename,
                    content_sha256=hashlib.sha256(content).hexdigest(),
                    byte_size=len(content),
                    media_type=media_type,
                    etag=etag,
                    last_modified=last_modified,
                    fetched_at=datetime.now(UTC),
                    status=200,
                )
                return HTTPResult(content, snapshot, upstream_updated_at)
        except OfficialHTTPError:
            raise
        except TimeoutError:
            raise OfficialHTTPError("request_timeout") from None
        except URLError as error:
            code = (
                "request_timeout"
                if isinstance(error.reason, TimeoutError) or monotonic() >= deadline
                else "upstream_unavailable"
            )
            raise OfficialHTTPError(code) from None
        except (OSError, HTTPException, ValueError):
            code = "request_timeout" if monotonic() >= deadline else "invalid_response"
            raise OfficialHTTPError(code) from None
    raise OfficialHTTPError("unsafe_redirect")
