import io
import json
import socket
from collections import deque
from contextlib import contextmanager
from datetime import UTC, datetime, timedelta
from email.message import Message
from email.utils import format_datetime

import pytest

from kei.acquisition import roboflow as rf
from kei.contracts.subscriptions import (
    RoboflowExportState,
    RoboflowMetadata,
    RoboflowSnapshot,
    RoboflowTarget,
)

KEY = "synthetic-rf-key-for-boundary-tests"
IDENTITY = "owner/boxes"
ENDPOINT = "/owner/boxes/6/yolov5pytorch"
LINK = "https://app.roboflow.com/ds/opaque-ticket?key=opaque-ticket"
CDN = f"https://{rf.STORAGE_HOST}/{rf.STORAGE_BUCKET}/owner/boxes/6/yolov5pytorch.zip"
TARGET = RoboflowTarget(
    kind="roboflow", workspace="owner", project="boxes", format="yolov5"
)


def reply(status=200, body=b"", **headers):
    if not isinstance(body, bytes):
        body = json.dumps(body).encode()
    message = Message()
    for name, value in headers.items():
        message[name.replace("_", "-")] = str(value)
    return status, body, message


def exported(link=LINK, version=6, format_="yolov5pytorch"):
    return reply(
        200,
        {
            "version": {"id": f"{IDENTITY}/{version}", "unknown": KEY},
            "export": {"format": format_, "link": link},
        },
    )


def project(*versions):
    return {
        "project": {
            "id": IDENTITY,
            "type": "object-detection",
            "classes": {"parcel": 4},
        },
        "versions": [
            {
                "id": f"{IDENTITY}/{n}",
                "images": 5,
                "splits": {"train": 5},
                "preprocessing": {"resize": {"width": 416, "download": LINK}},
                "augmentation": {"image": {"versions": "5"}, "opaque": {"token": KEY}},
                "created": 1735689600,
                "model": {"endpoint": LINK},
            }
            for n in versions
        ],
    }


class MockResponse(io.BytesIO):
    def __init__(self, status, content, headers):
        super().__init__(content)
        self.status = status
        self.headers = headers


@pytest.fixture
def network(monkeypatch):
    requests = []
    queued = deque()

    @contextmanager
    def response(host, path, deadline, *, key=None):
        requests.append((host, path, key, deadline))
        assert (key == KEY) if host == rf.API_HOST else key is None
        assert deadline > rf.monotonic()
        with MockResponse(*queued.popleft()) as value:
            yield value

    monkeypatch.setattr(rf, "_response", response)
    return requests, queued


@pytest.fixture
def fake_clock(monkeypatch):
    seconds = [0.0]
    waits = []

    def wait(duration):
        waits.append(duration)
        seconds[0] += duration

    monkeypatch.setattr(rf, "monotonic", lambda: seconds[0])
    monkeypatch.setattr(rf, "sleep", wait)
    return waits


def acquire(folder, states, *, seconds=180, limit=rf.MAX_EXPORT):
    snap = RoboflowSnapshot(
        kind="roboflow",
        workspace="owner",
        project="boxes",
        version=6,
        format="yolov5pytorch",
        observed_at=datetime.now(UTC),
        metadata=RoboflowMetadata(images=5),
    )
    state = RoboflowExportState(
        phase="waiting", deadline=datetime.now(UTC) + timedelta(seconds=seconds)
    )
    return rf.fetch_export(
        snap,
        KEY,
        folder,
        limit,
        state,
        lambda current: states.append(
            RoboflowExportState.model_validate_json(current.model_dump_json())
        ),
    )


def test_discovery_sorts_fixed_versions_and_minimizes_metadata(network):
    requests, queued = network
    queued.append(reply(body=project(6, 2, 4)))
    result = rf.discover(TARGET, KEY)
    assert [v.revision for v in result.versions] == [
        "rf-version-2",
        "rf-version-4",
        "rf-version-6",
    ]
    assert {v.representation for v in result.versions} == {"yolov5pytorch"}
    assert result.checkpoint == "2,4,6"
    value = result.versions[0].snapshot
    assert isinstance(value, RoboflowSnapshot)
    assert value.package is None
    assert value.metadata.preprocessing["resize"].width == 416
    assert value.metadata.augmentation["image"].versions == 5
    assert value.metadata.project_classes == {"parcel": 4}
    assert LINK not in result.model_dump_json()
    assert KEY not in result.model_dump_json()
    assert [(host, path) for host, path, _, _ in requests] == [
        (rf.API_HOST, f"/{IDENTITY}")
    ]


@pytest.mark.parametrize(
    "change,expected",
    [
        ({"has_more": True}, "invalid_response"),
        ({"next_cursor": "opaque"}, "invalid_response"),
        ({"total_versions": 3}, "invalid_response"),
        ({"versions": [{}]}, "invalid_response"),
        ({"versions": project(2)["versions"] * 101}, "invalid_result"),
    ],
)
def test_discovery_rejects_partial_or_malformed_results(network, change, expected):
    _, queued = network
    queued.append(reply(body={**project(2), **change}))
    with pytest.raises(rf.RoboflowError, match=expected):
        rf.discover(TARGET, KEY)


def test_discovery_accepts_exactly_one_hundred_large_version_numbers(network):
    _, queued = network
    queued.append(reply(body=project(*range(999_999_800, 999_999_900))))
    assert len(rf.discover(TARGET, KEY).versions) == 100


def test_poll_redirect_and_download_never_forward_bearer(network, fake_clock, tmp_path):
    requests, queued = network
    queued.extend(
        [
            reply(202, {"progress": 0.25, "secret": LINK}),
            exported(),
            reply(302, Location=CDN + "?signed=opaque"),
            reply(body=b"zip-bytes"),
        ]
    )
    states = []
    assert acquire(tmp_path, states).read_bytes() == b"zip-bytes"
    assert fake_clock == [2]
    assert [s.api_requests for s in states] == [1, 1, 2, 2]
    assert states[1].progress == 0.25
    assert states[-1].downloads == 1
    assert [(host, path) for host, path, _, _ in requests[:2]] == [
        (rf.API_HOST, ENDPOINT)
    ] * 2
    assert [row[2] for row in requests] == [KEY, KEY, None, None]
    assert all(
        KEY not in state.model_dump_json() and LINK not in state.model_dump_json()
        for state in states
    )


def test_refresh_stays_at_fixed_version_and_format(network, fake_clock, tmp_path):
    requests, queued = network
    queued.extend([exported(), reply(403), exported(), reply(body=b"full")])
    states = []
    output = acquire(tmp_path, states)
    assert output.name == "export-2.zip"
    assert list(tmp_path.iterdir()) == [output]
    assert [(host, path) for host, path, _, _ in requests if host == rf.API_HOST] == [
        (rf.API_HOST, ENDPOINT)
    ] * 2
    assert states[-1].downloads == 2


def test_only_two_download_rounds(network, fake_clock, tmp_path):
    requests, queued = network
    queued.extend([exported(), reply(410), exported(), reply(403)])
    with pytest.raises(rf.RoboflowError, match="export_link_expired"):
        acquire(tmp_path, [])
    assert len(requests) == 4


@pytest.mark.parametrize("seconds,expected_count", [(1, 1), (180, 24)])
def test_sustained_202_does_not_reset_deadline_or_poll_budget(
    network, fake_clock, tmp_path, seconds, expected_count
):
    requests, queued = network
    queued.extend([reply(202, {"progress": 0.1})] * expected_count)
    states = []
    with pytest.raises(rf.RoboflowError, match="request_timeout"):
        acquire(tmp_path, states, seconds=seconds)
    assert len(requests) == expected_count
    assert {state.deadline for state in states} == {states[0].deadline}
    assert not list(tmp_path.iterdir())


@pytest.mark.parametrize("header", ["120", "date"])
def test_long_retry_after_is_persisted(network, fake_clock, tmp_path, header):
    _, queued = network
    latest = datetime.now(UTC) + timedelta(seconds=120)
    queued.append(
        reply(429, Retry_After=format_datetime(latest) if header == "date" else header)
    )
    states = []
    with pytest.raises(rf.RoboflowError, match="rate_limited") as caught:
        acquire(tmp_path, states)
    assert states[-1].retry_not_before == caught.value.retry_not_before
    assert abs((states[-1].retry_not_before - latest).total_seconds()) < 2
    assert not fake_clock


def test_short_retry_after_is_honored_before_retry(network, fake_clock, tmp_path):
    _, queued = network
    queued.extend([reply(429, Retry_After="3"), exported(), reply(body=b"zip")])
    states = []
    acquire(tmp_path, states)
    assert 2.9 < fake_clock[0] <= 3
    assert states[1].retry_not_before is not None and states[2].retry_not_before is None


@pytest.mark.parametrize(
    "status,code,count",
    [
        (401, "access_denied", 1),
        (403, "access_denied", 1),
        (415, "unsupported_format", 1),
        (503, "upstream_unavailable", 3),
    ],
)
def test_error_status_stops_after_bounded_attempts(
    network, fake_clock, tmp_path, status, code, count
):
    requests, queued = network
    queued.extend([reply(status, KEY)] * count)
    with pytest.raises(rf.RoboflowError, match=code) as caught:
        acquire(tmp_path, [])
    assert KEY not in str(caught.value)
    assert len(requests) == count


@pytest.mark.parametrize(
    "link",
    [
        "https://other.example/ds/ticket",
        "http://app.roboflow.com/ds/ticket",
        "https://app.roboflow.com:444/ds/ticket",
        "https://app.roboflow.com@other.example/ds/ticket",
        f"https://app.roboflow.com/ds/{KEY}",
        "https://storage.googleapis.com/another-bucket/boxes.zip",
        f"https://storage.googleapis.com/{rf.STORAGE_BUCKET}/%2e%2e/boxes.zip",
    ],
)
def test_url_policy_denies_out_of_scope_links_before_sending(network, tmp_path, link):
    requests, queued = network
    queued.append(exported(link))
    with pytest.raises(rf.RoboflowError, match="unsafe_redirect"):
        acquire(tmp_path, [])
    assert len(requests) == 1


def test_redirect_target_checked_before_request(network, tmp_path):
    requests, queued = network
    queued.extend([exported(), reply(302, Location="https://other.example/file.zip")])
    with pytest.raises(rf.RoboflowError, match="unsafe_redirect"):
        acquire(tmp_path, [])
    assert len(requests) == 2


@pytest.mark.parametrize(
    "ip", ["127.0.0.1", "198.18.0.185", "239.1.2.3", "::ffff:127.0.0.1"]
)
def test_nonpublic_address_is_never_dialed(monkeypatch, ip):
    monkeypatch.setattr(
        socket,
        "getaddrinfo",
        lambda *args, **kwargs: [
            (socket.AF_INET, socket.SOCK_STREAM, 6, "", (ip, 443)),
        ],
    )
    monkeypatch.setattr(socket, "socket", lambda *args: pytest.fail("unexpected dial"))
    with pytest.raises(rf.RoboflowError, match="unsafe_redirect"):
        rf._connect(rf.API_HOST, rf.monotonic() + 1)


@pytest.mark.parametrize(
    "response,code",
    [
        (reply(body=b"a", Content_Length=2), "invalid_response"),
        (reply(body=b"abcd", Content_Length=4), "file_too_large"),
        (reply(body=b"abcd"), "file_too_large"),
        (reply(206, b"abc", Content_Length=3), "invalid_response"),
        (
            reply(body=b"abc", Transfer_Encoding="chunked", Content_Length=3),
            "invalid_response",
        ),
    ],
)
def test_bounded_body_ignores_claims_and_never_accepts_partial_payload(
    network, tmp_path, response, code
):
    _, queued = network
    queued.extend([exported(), response])
    with pytest.raises(rf.RoboflowError, match=code):
        acquire(tmp_path, [], limit=3)


@pytest.mark.parametrize(
    "response", [reply(body=b"not JSON"), exported(version=7), exported(format_="coco")]
)
def test_bad_export_body_never_downloads(network, tmp_path, response):
    requests, queued = network
    queued.append(response)
    with pytest.raises(rf.RoboflowError, match="invalid_response"):
        acquire(tmp_path, [])
    assert len(requests) == 1
