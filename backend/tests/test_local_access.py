from typing import NoReturn

import pytest
from fastapi.testclient import TestClient
from httpx2 import Response
from sqlalchemy.exc import OperationalError

from kei.adapters.blobs import BlobIntegrityError
from kei.bootstrap import create_app
from kei.modules.catalog import CatalogError


def assert_denial_headers(response: Response) -> None:
    assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["Cache-Control"] == "no-store"
    assert "access-control-allow-origin" not in response.headers


@pytest.mark.parametrize(
    ("host", "origin"),
    [
        ("127.0.0.1:8000", "http://127.0.0.1:8000"),
        ("localhost:5173", "http://localhost:5173"),
        ("[::1]:8000", "http://[::1]:8000"),
        ("localhost", "http://localhost:80"),
    ],
)
def test_local_same_origin_requests_and_proxy_host(host: str, origin: str) -> None:
    with TestClient(create_app(), client=("127.0.0.1", 50000)) as client:
        response = client.get(
            "/api/v1/health",
            headers={"Host": host, "Origin": origin, "Sec-Fetch-Site": "same-origin"},
        )
    assert response.status_code == 200
    assert response.headers["Cross-Origin-Resource-Policy"] == "same-origin"
    assert response.headers["Cache-Control"] == "no-store"


@pytest.mark.parametrize(
    "headers",
    [
        {"Host": "evil.example"},
        {"Host": "127.0.0.1.evil.example"},
        {"Host": "127.0.0.1:99999"},
        {"Host": "localhost:bad"},
        {"Host": "127.0.0.1:0"},
        {"Origin": "https://evil.example"},
        {"Origin": "null"},
        {"Origin": "http://127.0.0.1:8001"},
        {"Origin": "http://localhost:8000"},
        {"Origin": "https://127.0.0.1:8000"},
        {"Origin": "http://127.0.0.1:8000/"},
        {"Origin": "http://user@127.0.0.1:8000"},
        {"Origin": "http://127.0.0.1:8000?"},
        {"Origin": "http://127.0.0.1:8000#"},
        {"Sec-Fetch-Site": "cross-site"},
        {"Sec-Fetch-Site": "same-site"},
        {"Sec-Fetch-Site": "invalid"},
    ],
)
def test_remote_hosts_and_cross_origin_browser_requests_rejected(headers: dict) -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1:8000", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get("/api/v1/health", headers=headers)
    assert response.status_code in (400, 403)
    assert_denial_headers(response)


@pytest.mark.parametrize(
    "peer", ["192.168.1.20", "203.0.113.1", "testclient", "::ffff:192.168.1.20"]
)
def test_non_loopback_peer_rejected_even_with_forwarded_headers(peer: str) -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=(peer, 50000)
    ) as client:
        response = client.get(
            "/api/v1/health", headers={"X-Forwarded-For": "127.0.0.1"}
        )
    assert response.status_code == 403
    assert_denial_headers(response)


def test_local_cli_and_direct_browser_navigation_still_work() -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        assert client.get("/openapi.json").status_code == 200
        assert (
            client.get("/docs", headers={"Sec-Fetch-Site": "none"}).status_code == 200
        )


def test_cross_site_form_post_does_not_reach_catalog(client: TestClient) -> None:
    response = client.post(
        "/api/v1/sources",
        headers={"Origin": "https://evil.example", "Sec-Fetch-Site": "cross-site"},
        json={"name": "不应登记的来源"},
    )
    assert response.status_code == 403
    assert_denial_headers(response)
    assert client.get("/api/v1/sources").json() == []


def test_duplicate_origin_headers_are_rejected() -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get(
            "/api/v1/health",
            headers=[("Origin", "http://127.0.0.1"), ("Origin", "http://127.0.0.1")],
        )
    assert response.status_code == 403
    assert_denial_headers(response)


@pytest.mark.parametrize("header", ["Host", "Sec-Fetch-Site"])
def test_duplicate_address_or_site_headers_rejected(header: str) -> None:
    value = "127.0.0.1" if header == "Host" else "same-origin"
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get(
            "/api/v1/health", headers=[(header, value), (header, value)]
        )
    assert response.status_code in (400, 403)
    assert_denial_headers(response)


def test_browser_preflight_cannot_open_cross_origin_access() -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        response = client.options(
            "/api/v1/sources",
            headers={
                "Origin": "https://evil.example",
                "Access-Control-Request-Method": "POST",
            },
        )
    assert response.status_code == 403
    assert_denial_headers(response)


def test_empty_port_is_not_normalized_to_same_origin() -> None:
    with TestClient(
        create_app(), base_url="http://localhost", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get("/api/v1/health", headers={"Origin": "http://localhost:"})
    assert response.status_code == 403
    assert_denial_headers(response)


@pytest.mark.parametrize("asynchronous", [False, True])
def test_unexpected_errors_have_protection_without_exposing_or_swallowing_exception(
    asynchronous: bool,
) -> None:
    app = create_app()

    def sync_failure() -> NoReturn:
        raise RuntimeError("合成异常：内部诊断不应回传")

    async def async_failure() -> NoReturn:
        raise RuntimeError("合成异常：内部诊断不应回传")

    app.add_api_route(
        "/__test_failure",
        async_failure if asynchronous else sync_failure,
        response_model=None,
    )
    with TestClient(
        app,
        base_url="http://127.0.0.1",
        client=("127.0.0.1", 50000),
        raise_server_exceptions=False,
    ) as client:
        response = client.get("/__test_failure")
    assert response.status_code == 500
    assert response.text == "Internal Server Error"
    assert_denial_headers(response)

    with TestClient(
        app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        with pytest.raises(RuntimeError, match="合成异常"):
            client.get("/__test_failure")


@pytest.mark.parametrize(
    ("error", "status", "detail"),
    [
        (CatalogError(409, "合成业务拒绝"), 409, "合成业务拒绝"),
        (BlobIntegrityError("合成原件拒绝"), 503, "合成原件拒绝"),
        (
            OperationalError("probe", {}, RuntimeError("合成数据库故障")),
            503,
            "数据库暂不可用。",
        ),
    ],
)
def test_known_errors_keep_their_status_detail_and_protection(
    error: Exception, status: int, detail: str
) -> None:
    app = create_app()

    def failure() -> NoReturn:
        raise error

    app.add_api_route("/__test_known_failure", failure, response_model=None)
    with TestClient(
        app, base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get("/__test_known_failure")
    assert response.status_code == status
    assert response.json() == {"detail": detail}
    assert_denial_headers(response)
