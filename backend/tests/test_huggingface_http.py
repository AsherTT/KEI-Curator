"""HF 公开传输入口的回归；合成响应及本机 socket，不依赖数据库或公网。"""

import io
import json
import socket
import socketserver
import threading
import time
from datetime import UTC, datetime, timedelta
from email.message import Message
from email.utils import format_datetime
from http.client import HTTPConnection
from types import SimpleNamespace

import pytest

from kei.acquisition import huggingface as hf

REPO = "owner/dataset"
SHA = "a" * 40
PATH = "data.csv"
BODY = b"column\nvalue\n"
SEAMS = ("resolve", "check", "fetch")


def _body(seam):
    if seam == "resolve":
        return json.dumps(
            {"id": REPO, "sha": SHA, "private": False, "gated": False}
        ).encode()
    if seam == "check":
        return json.dumps([{"path": PATH, "type": "file", "size": len(BODY)}]).encode()
    return BODY


def _call(seam, **kwargs):
    if seam == "resolve":
        return hf.resolve_commit(REPO, "main", **kwargs)
    if seam == "check":
        return hf.check_file(REPO, PATH, SHA, **kwargs)
    return hf.fetch_file(REPO, PATH, SHA, **kwargs)


class Response:
    def __init__(self, seam, *, status=200, headers=(), delay=0):
        self.status = status
        self.headers = Message()
        self.headers["X-Repo-Commit"] = SHA
        for name, value in headers:
            self.headers[name] = value
        self.stream = io.BytesIO(_body(seam))
        self.delay = delay
        self.closed = False

    def read1(self, size):
        time.sleep(self.delay)
        return self.stream.read(min(size, 3) if self.delay else size)

    def close(self):
        self.closed = True


@pytest.mark.parametrize("seam", SEAMS)
@pytest.mark.parametrize(
    "headers",
    [
        (("Transfer-Encoding", "gzip"),),
        (("Transfer-Encoding", "gzip, chunked"),),
        (("Transfer-Encoding", "identity"),),
        (("Transfer-Encoding", "chunked"), ("Transfer-Encoding", "chunked")),
        (("Transfer-Encoding", "chunked"), ("Content-Length", "13")),
        (("Content-Length", "13"), ("Content-Length", "13")),
    ],
)
def test_reject_ambiguous_framing(monkeypatch, seam, headers):
    headers = tuple(
        (name, str(len(_body(seam))) if name == "Content-Length" else value)
        for name, value in headers
    )
    response = Response(seam, headers=headers)
    monkeypatch.setattr(hf, "_open", lambda *args, **kwargs: response)
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam)
    assert error.value.code == "invalid_response"
    assert response.closed


@pytest.mark.parametrize("seam", SEAMS)
def test_accept_single_chunked_representation(monkeypatch, seam):
    response = Response(seam, headers=(("Transfer-Encoding", "chunked"),))
    monkeypatch.setattr(hf, "_open", lambda *args, **kwargs: response)
    assert _call(seam)
    assert response.closed


@pytest.mark.parametrize("seam", SEAMS)
@pytest.mark.parametrize("kind", ("date", "seconds", "invalid", "missing", "past"))
def test_rate_limit_retry_after(monkeypatch, seam, kind):
    before = datetime.now(UTC)
    future = before.replace(microsecond=0) + timedelta(days=365)
    values = {
        "date": format_datetime(future, usegmt=True),
        "seconds": "120",
        "invalid": "tomorrow",
        "missing": None,
        "past": "Sat, 01 Jan 2000 00:00:00 GMT",
    }
    value = values[kind]
    headers = () if value is None else (("Retry-After", value),)
    response = Response(seam, status=429, headers=headers)
    monkeypatch.setattr(hf, "_open", lambda *args, **kwargs: response)
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam)
    after = datetime.now(UTC)
    assert error.value.code == "rate_limited"
    retry = error.value.retry_not_before
    if kind == "date":
        assert retry == future
    else:
        seconds = 120 if kind == "seconds" else 0 if kind == "past" else 60
        assert before + timedelta(seconds=seconds) <= retry
        assert retry <= after + timedelta(seconds=seconds)
    assert response.closed


@pytest.mark.parametrize("seam", SEAMS)
def test_total_deadline_stops_continuous_body_progress(monkeypatch, seam):
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.03)
    response = Response(seam, delay=0.015)
    monkeypatch.setattr(hf, "_open", lambda *args, **kwargs: response)
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam)
    assert error.value.code == "request_timeout"
    assert response.closed


@pytest.mark.parametrize("seam", SEAMS)
def test_expired_shared_deadline_does_not_open(monkeypatch, seam):
    opened = []
    monkeypatch.setattr(hf, "_open", lambda *args, **kwargs: opened.append(args))
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam, deadline=time.monotonic() - 1)
    assert error.value.code == "request_timeout"
    assert opened == []


def test_one_deadline_spans_metadata_content_and_redirect(monkeypatch):
    """每段均能在 socket 预算内完成，累计预算须跨公开入口和跳转生效。"""
    opened = []
    responses = []
    cache = f"https://huggingface.co/api/resolve-cache/datasets/{REPO}/{SHA}/{PATH}"

    def open_response(request, *, timeout, **kwargs):
        opened.append((request.full_url, timeout))
        time.sleep(0.018)
        seam = ("resolve", "check", "fetch", "fetch")[len(opened) - 1]
        response = Response(seam)
        if len(opened) == 3:
            response.status = 307
            response.headers["Location"] = cache
        responses.append(response)
        return response

    monkeypatch.setattr(hf, "_open", open_response)
    deadline = time.monotonic() + 0.06
    assert hf.resolve_commit(REPO, "main", deadline=deadline).commit_sha == SHA
    assert hf.check_file(REPO, PATH, SHA, deadline=deadline) == len(BODY)
    with pytest.raises(hf.HuggingFaceError) as error:
        hf.fetch_file(REPO, PATH, SHA, deadline=deadline)
    assert error.value.code == "request_timeout"
    assert all(response.closed for response in responses)
    assert 3 <= len(opened) <= 4
    assert opened[-1][1] < opened[0][1]


@pytest.fixture
def wire(monkeypatch):
    """只替换 TLS 建连为本机 socket，保留生产 opener/HTTPResponse/读取路径。"""
    state = {"seam": "fetch", "mode": "fast", "requests": 0}

    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            while self.rfile.readline().strip():
                pass
            state["requests"] += 1
            body = _body(state["seam"])
            headers = f"X-Repo-Commit: {SHA}\r\n".encode()
            try:
                self.wfile.write(b"HTTP/1.1 200 OK\r\n")
                if state["mode"] == "headers":
                    self.wfile.write(b"X-Slow: ")
                    for _ in range(16):
                        self.wfile.write(b"x")
                        time.sleep(0.025)
                    self.wfile.write(b"\r\n")
                self.wfile.write(headers)
                if state["mode"] == "chunk_header":
                    self.wfile.write(b"Transfer-Encoding: chunked\r\n\r\n")
                    for _ in range(16):
                        self.wfile.write(b"0")
                        time.sleep(0.025)
                    self.wfile.write(f"{len(body):x}\r\n".encode())
                    self.wfile.write(body + b"\r\n0\r\n\r\n")
                else:
                    self.wfile.write(f"Content-Length: {len(body)}\r\n\r\n".encode())
                    self.wfile.write(body)
            except OSError:
                pass  # 生产 deadline 关闭 socket 是预期行为。

    class Server(socketserver.ThreadingTCPServer):
        daemon_threads = True

    server = Server(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()

    def connect(connection):
        connection.sock = socket.create_connection(
            server.server_address, timeout=connection.timeout
        )

    class PlainSocket:
        def __init__(self, sock):
            self.sock = sock

        def __getattr__(self, name):
            return getattr(self.sock, name)

        def do_handshake(self):
            pass

    monkeypatch.setattr(HTTPConnection, "connect", connect)
    monkeypatch.setattr(
        hf,
        "_ctx",
        lambda: SimpleNamespace(wrap_socket=lambda sock, **kwargs: PlainSocket(sock)),
    )
    try:
        yield state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


@pytest.mark.parametrize("seam", SEAMS)
@pytest.mark.parametrize("mode", ("headers", "chunk_header"))
def test_watchdog_interrupts_slow_protocol_progress(monkeypatch, wire, seam, mode):
    wire.update(seam=seam, mode=mode)
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.1)
    started = time.monotonic()
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam)
    assert error.value.code == "request_timeout"
    assert time.monotonic() - started < 0.32
    assert wire["requests"] == 1


@pytest.mark.parametrize("seam", SEAMS)
@pytest.mark.parametrize("mode", ("headers", "chunk_header"))
def test_watchdog_attribution_survives_late_monotonic_tick(
    monkeypatch, wire, seam, mode
):
    # The wait can finish before the next visible tick of the deadline clock.
    wire.update(seam=seam, mode=mode)
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.1)
    monkeypatch.setattr(hf, "monotonic", lambda: 42.0)
    with pytest.raises(hf.HuggingFaceError, match="request_timeout"):
        _call(seam)
    assert wire["requests"] == 1


@pytest.fixture
def watchdogs(monkeypatch):
    timers = []

    def timer(*args, **kwargs):
        instance = threading.Timer(*args, **kwargs)
        timers.append(instance)
        return instance

    monkeypatch.setattr(hf, "Timer", timer, raising=False)
    yield timers
    for timer in timers:
        timer.join(timeout=0.2)
        assert not timer.is_alive()


def test_response_close_cancels_watchdog(wire, watchdogs):
    assert hf.fetch_file(REPO, PATH, SHA).content == BODY
    assert watchdogs


@pytest.fixture
def proxy_wire(monkeypatch):
    """真实HTTP代理CONNECT与ClientHello；TLS不发ServerHello以检测握手预算。"""
    state = {"mode": "connect_headers", "connects": [], "client_hello": False}

    class Handler(socketserver.StreamRequestHandler):
        def handle(self):
            self.request.settimeout(1)
            state["connects"].append(self.rfile.readline())
            while self.rfile.readline().strip():
                pass
            try:
                if state["mode"] == "connect_headers":
                    self.wfile.write(b"HTTP/1.1 200 Connection established\r\nX-Slow: ")
                    for _ in range(16):
                        self.wfile.write(b"x")
                        time.sleep(0.025)
                    self.wfile.write(b"\r\n\r\n")
                else:
                    time.sleep(0.1)
                    self.wfile.write(b"HTTP/1.1 200 Connection established\r\n\r\n")
                    state["client_hello"] = bool(self.request.recv(4096))
                    self.request.recv(4096)
            except OSError:
                pass

    class Server(socketserver.ThreadingTCPServer):
        daemon_threads = True

    server = Server(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    monkeypatch.setenv("NO_PROXY", "")
    monkeypatch.setenv("no_proxy", "")
    try:
        yield f"http://127.0.0.1:{server.server_address[1]}", state
    finally:
        server.shutdown()
        server.server_close()
        thread.join(timeout=2)


@pytest.mark.parametrize("seam", SEAMS)
def test_proxy_connect_header_progress_obeys_deadline(
    monkeypatch, proxy_wire, watchdogs, seam
):
    proxy, state = proxy_wire
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.1)
    started = time.monotonic()
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam, proxy=proxy)
    assert error.value.code == "request_timeout"
    assert time.monotonic() - started < 0.3
    assert state["connects"] == [b"CONNECT huggingface.co:443 HTTP/1.1\r\n"]
    assert watchdogs


@pytest.mark.parametrize("seam", SEAMS)
def test_proxy_tls_handshake_uses_remaining_deadline(
    monkeypatch, proxy_wire, watchdogs, seam
):
    proxy, state = proxy_wire
    state["mode"] = "tls"
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.2)
    context = hf._ctx()
    wrap_socket = context.wrap_socket
    handshake_budgets = []

    def wrap(sock, *args, **kwargs):
        handshake_budgets.append(sock.gettimeout())
        return wrap_socket(sock, *args, **kwargs)

    monkeypatch.setattr(context, "wrap_socket", wrap)
    monkeypatch.setattr(hf, "_ctx", lambda: context)
    started = time.monotonic()
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam, proxy=proxy)
    assert error.value.code == "request_timeout"
    assert time.monotonic() - started < 0.28
    assert len(handshake_budgets) == 1
    assert 0 < handshake_budgets[0] < 0.15
    assert state["client_hello"]
    assert watchdogs


@pytest.mark.parametrize("seam", SEAMS)
def test_proxy_watchdog_interruption_is_timeout_before_clock_deadline(
    monkeypatch, proxy_wire, watchdogs, seam
):
    """定时器主动中断的因果标志优先于随后一次时钟比较。"""
    proxy, state = proxy_wire
    monkeypatch.setattr(hf, "TOTAL_TIMEOUT", 0.2)
    factory = hf.Timer
    monkeypatch.setattr(
        hf, "Timer", lambda interval, callback: factory(interval / 4, callback)
    )
    with pytest.raises(hf.HuggingFaceError) as error:
        _call(seam, proxy=proxy)
    assert error.value.code == "request_timeout"
    assert state["connects"] == [b"CONNECT huggingface.co:443 HTTP/1.1\r\n"]
    assert watchdogs
