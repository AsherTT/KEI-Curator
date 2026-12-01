"""HF 固定提交快照：受控 HTTP fixture 覆盖边界与负例，不触真实网络。"""

import threading
from http.server import BaseHTTPRequestHandler, HTTPServer

import pytest

from kei.acquisition import huggingface as hf

REPO = "owner/dataset"
SHA = "a" * 40
OTHER_SHA = "b" * 40
PATH = "prompts.csv"
BODY = b"act,prompt\n1,hello\n"


def _resolve(repo=REPO, sha=SHA, path=PATH):
    return f"https://huggingface.co/datasets/{repo}/resolve/{sha}/{path}"


def _cache(repo=REPO, sha=SHA, path=PATH, etag='"abc"'):
    return (
        f"https://huggingface.co/api/resolve-cache/datasets/{repo}/{sha}/{path}"
        f"?etag={etag}"
    )


class Reply:
    def __init__(self, status=200, headers=None, body=b"", location=None):
        self.status = status
        self.headers = dict(headers or {})
        if location:
            self.headers["Location"] = location
        self.body = body


@pytest.fixture
def server():
    """按请求路径返回预设响应；记录每个请求用于断言。"""
    state = {"routes": {}, "requests": [], "sequence": []}

    class Handler(BaseHTTPRequestHandler):
        def do_GET(self):  # noqa: N802
            state["requests"].append(self.path)
            route = state["routes"].get(self.path)
            if route is None and state["sequence"]:
                route = state["sequence"].pop(0)
            if route is None:
                self.send_response(404)
                self.end_headers()
                return
            self.send_response(route.status)
            for k, v in route.headers.items():
                self.send_header(k, v)
            if "Content-Length" not in route.headers:
                self.send_header("Content-Length", str(len(route.body)))
            self.end_headers()
            if route.body:
                self.wfile.write(route.body)

        def log_message(self, *args):  # 静音
            return

    httpd = HTTPServer(("127.0.0.1", 0), Handler)
    thread = threading.Thread(target=httpd.serve_forever, daemon=True)
    thread.start()
    base = f"http://127.0.0.1:{httpd.server_address[1]}"
    try:
        yield base, state
    finally:
        httpd.shutdown()
        httpd.server_close()
        thread.join(timeout=5)


def test_loopback_proxy_only(monkeypatch):
    for bad in (
        "http://10.0.0.1:8080",
        "http://evil.example:3128",
        "socks5://127.0.0.1:1080",
        "http://user:pw@127.0.0.1:7897",
    ):
        with pytest.raises(hf.HuggingFaceError) as err:
            hf._loopback_proxy(bad)
        assert err.value.code == "invalid_target"
    assert hf._loopback_proxy(None) == {}
    assert hf._loopback_proxy("http://127.0.0.1:7897") == {
        "http": "http://127.0.0.1:7897",
        "https": "http://127.0.0.1:7897",
    }


def test_allowed_jump_shape():
    ok = _cache()
    assert hf._is_allowed_jump(_resolve(), ok, REPO, PATH, SHA)
    # 跨 host
    assert not hf._is_allowed_jump(
        _resolve(), "https://us.aws.cdn.hf.co/xet/abc?x=1", REPO, PATH, SHA
    )
    # 改 SHA
    assert not hf._is_allowed_jump(_resolve(), _cache(sha=OTHER_SHA), REPO, PATH, SHA)
    # 改仓库
    assert not hf._is_allowed_jump(_resolve(), _cache(repo="other/d"), REPO, PATH, SHA)
    # 改路径
    assert not hf._is_allowed_jump(_resolve(), _cache(path="x.csv"), REPO, PATH, SHA)


def test_reject_unsafe_targets():
    for repo, path, sha in (
        ("no-slash", PATH, SHA),
        (REPO, "../etc/passwd", SHA),
        (REPO, PATH, "short"),
        (REPO, PATH, "A" * 40),
    ):
        with pytest.raises(hf.HuggingFaceError) as err:
            hf.fetch_file(repo, path, sha)
        assert err.value.code == "invalid_target"


def test_reject_traversal_in_repo_and_revision():
    """纵深防御：传输层正则也必须拒绝穿越，不能只依赖契约层拦截。"""
    for repo in ("../etc", "owner/..", "owner/.hidden", "a/", "/b", "a//b", "./x"):
        with pytest.raises(hf.HuggingFaceError) as err:
            hf._safe_repo(repo)
        assert err.value.code == "invalid_target", repo
    for revision in ("..", ".", ".hidden", "", "a/../b"):
        with pytest.raises(hf.HuggingFaceError) as err:
            hf._safe_revision(revision)
        assert err.value.code == "invalid_target", revision
    # 合法值仍接受
    assert hf._safe_repo("owner/dataset") == "owner/dataset"
    assert hf._safe_revision("main") == "main"
    assert hf._safe_revision("v1.0-rc_2") == "v1.0-rc_2"


def test_https_only_for_hf(server):
    """HF 传输层只接受 https://huggingface.co，本地 http fixture 不能被当作目标。"""
    with pytest.raises(hf.HuggingFaceError) as err:
        hf._validate_hf_url("http://huggingface.co/api/x")
    assert err.value.code == "unsafe_redirect"
    with pytest.raises(hf.HuggingFaceError) as err:
        hf._validate_hf_url("https://evil.example/api/x")
    assert err.value.code == "unsafe_redirect"
    with pytest.raises(hf.HuggingFaceError) as err:
        hf._validate_hf_url("https://huggingface.co:8443/api/x")
    assert err.value.code == "unsafe_redirect"
    # 正确形态通过
    hf._validate_hf_url(
        "https://huggingface.co/api/datasets/owner/dataset/revision/main"
    )


def test_asset_kind_inference():
    assert hf.asset_kind_for("data.csv") == "table"
    assert hf.asset_kind_for("book.xlsx") == "table"
    assert hf.asset_kind_for("BOOK.XLSM") == "table"
    assert hf.asset_kind_for("README.md") == "text"
    assert hf.asset_kind_for("notes.txt") == "text"


def test_budget_constant():
    # HF 预算严格小于官方源的 10 MiB。
    assert hf.MAX_FILE_BYTES == 1024 * 1024
    assert hf.MAX_FILE_BYTES < 10 * 1024 * 1024
