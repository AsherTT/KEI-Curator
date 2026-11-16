"""用真实短子进程验证监督契约；不验证或冒称执行Docling解析。"""

import hashlib
import json
import os
import subprocess
import sys
import time
from pathlib import Path
from textwrap import dedent

import pytest

from kei.contracts.processing import PdfConfig
from kei.processing import documents
from kei.processing.documents import DocumentError, DocumentProcessor

CHILD_PREAMBLE = dedent(
    """\
    import json
    import os
    import sys
    import time
    from pathlib import Path

    folder = Path(sys.argv[1])
    resources = {}
    """
)

WRITE_SUCCESS = dedent(
    """\
    report = {
        "rule_version": "m3-pdf-1",
        "integrity_status": "passed",
        "semantic_status": "needs_review",
    }
    for filename in (
        "docling-document.json", "document.md", "source-map.json",
        "document-quality.json",
    ):
        (folder / filename).write_text("synthetic supervisor fixture", encoding="utf-8")
    (folder / "result.json").write_text(
        json.dumps({"quality_report": report, "resources": resources}),
        encoding="utf-8",
    )
    """
)


def processor_for(
    tmp_path: Path, child_source: str = WRITE_SUCCESS
) -> tuple[DocumentProcessor, Path]:
    if os.name == "nt":
        assert tmp_path.resolve().is_relative_to(documents.STORAGE.resolve())
    runtime = tmp_path / "runtime"
    models = tmp_path / "models"
    work = tmp_path / "work"
    runtime.mkdir()
    models.mkdir()
    lock = b"supervisor fixture runtime lock\n"
    model = b"supervisor fixture model\n"
    (runtime / "uv.lock").write_bytes(lock)
    (runtime / "convert.py").write_text(CHILD_PREAMBLE + child_source, encoding="utf-8")
    (models / "small-model.bin").write_bytes(model)
    bundle = {
        "schema_version": 1,
        "docling_version": "2.150.0",
        "runtime_lock_sha256": hashlib.sha256(lock).hexdigest(),
        "files": [
            {
                "path": "small-model.bin",
                "sha256": hashlib.sha256(model).hexdigest(),
                "bytes": len(model),
            }
        ],
    }
    (models / "bundle.json").write_text(json.dumps(bundle), encoding="utf-8")
    source = tmp_path / "input.pdf"
    source.write_bytes(b"%PDF-1.4\nsynthetic supervisor fixture\n%%EOF\n")
    processor = DocumentProcessor(runtime, models, work)
    processor.python = Path(sys.executable)
    return processor, source


def assert_work_clean(processor: DocumentProcessor) -> None:
    assert list(processor.work_root.iterdir()) == []


def assert_process_exited(pid: int) -> None:
    if os.name != "nt":
        with pytest.raises(ProcessLookupError):
            os.kill(pid, 0)
        return
    import ctypes
    from ctypes import wintypes

    kernel = ctypes.WinDLL("kernel32", use_last_error=True)
    kernel.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
    kernel.OpenProcess.restype = wintypes.HANDLE
    kernel.WaitForSingleObject.argtypes = [wintypes.HANDLE, wintypes.DWORD]
    kernel.WaitForSingleObject.restype = wintypes.DWORD
    kernel.CloseHandle.argtypes = [wintypes.HANDLE]
    handle = kernel.OpenProcess(0x00100000, False, pid)
    if not handle:
        assert ctypes.get_last_error() == 87  # ERROR_INVALID_PARAMETER: PID已不存在。
        return
    try:
        # Job关闭会启动进程树终止；等待内核完成回收，而不假设同一瞬间已结束。
        assert kernel.WaitForSingleObject(handle, 5000) == 0  # WAIT_OBJECT_0: 已终止。
    finally:
        kernel.CloseHandle(handle)


def test_identity_hashes_real_bundle_and_files(tmp_path: Path) -> None:
    processor, _ = processor_for(tmp_path)
    expected = hashlib.sha256(
        (processor.model_root / "bundle.json").read_bytes()
    ).hexdigest()
    assert processor.identity() == expected


@pytest.mark.parametrize(
    "damage",
    ["missing_bundle", "missing_model", "model_hash", "model_size", "lock", "python"],
)
def test_identity_rejects_missing_or_changed_runtime(
    tmp_path: Path, damage: str
) -> None:
    processor, _ = processor_for(tmp_path)
    bundle_path = processor.model_root / "bundle.json"
    model_path = processor.model_root / "small-model.bin"
    if damage == "missing_bundle":
        bundle_path.unlink()
    elif damage == "missing_model":
        model_path.unlink()
    elif damage == "model_hash":
        original = model_path.read_bytes()
        model_path.write_bytes(b"x" * len(original))
    elif damage == "model_size":
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        bundle["files"][0]["bytes"] += 1
        bundle_path.write_text(json.dumps(bundle), encoding="utf-8")
    elif damage == "lock":
        (processor.runtime_root / "uv.lock").write_bytes(b"changed lock\n")
    else:
        processor.python = processor.runtime_root / "missing-python.exe"
    with pytest.raises(DocumentError) as caught:
        processor.identity()
    assert caught.value.code == "model_missing"
    assert str(tmp_path) not in caught.value.detail
    assert not processor.work_root.exists()


def test_changed_bundle_cannot_replace_fixed_revision(tmp_path: Path) -> None:
    processor, source = processor_for(tmp_path)
    original_revision = processor.identity()
    bundle_path = processor.model_root / "bundle.json"
    bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
    bundle["fixture_revision"] = "second"
    bundle_path.write_text(json.dumps(bundle), encoding="utf-8")
    assert processor.identity() != original_revision
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(), original_revision)
    assert caught.value.code == "processor_unavailable"
    assert not processor.work_root.exists()


def test_worker_has_isolated_environment_and_cleans_work(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    monkeypatch.setenv("KEI_DATABASE_URL", "synthetic-private-database-marker")
    monkeypatch.setenv("KEI_TEST_DATABASE_URL", "synthetic-private-test-marker")
    source_code = dedent(
        """\
        resources = {
            "database_env_present": "KEI_DATABASE_URL" in os.environ,
            "test_database_env_present": "KEI_TEST_DATABASE_URL" in os.environ,
            "paths": {
                key: os.environ.get(key) for key in (
                    "TEMP", "TMP", "HOME", "USERPROFILE", "XDG_CACHE_HOME",
                    "HF_HOME", "HF_HUB_CACHE", "TORCH_HOME",
                )
            },
            "offline": {
                key: os.environ.get(key) for key in (
                    "HF_HUB_OFFLINE", "TRANSFORMERS_OFFLINE",
                    "HF_HUB_DISABLE_TELEMETRY",
                )
            },
            "pid": os.getpid(),
        }
        """
    )
    processor, source = processor_for(tmp_path, source_code + WRITE_SUCCESS)
    result = processor.convert(source, PdfConfig(), processor.identity())
    assert result.resources["database_env_present"] is False
    assert result.resources["test_database_env_present"] is False
    for value in result.resources["paths"].values():
        assert value
        assert Path(value).resolve().is_relative_to(documents.STORAGE.resolve())
    assert set(result.resources["offline"].values()) == {"1"}
    assert result.quality_report["semantic_status"] == "needs_review"
    assert len(result.artifacts) == 4
    assert all(content for _, _, _, content, _ in result.artifacts)
    if os.name == "nt":
        assert result.resources["memory_limit_bytes"] == documents.MEMORY_LIMIT
        assert result.resources["peak_memory_bytes"] > 0
    assert_process_exited(result.resources["pid"])
    assert_work_clean(processor)


def test_real_timeout_terminates_child_and_cleans_work(tmp_path: Path) -> None:
    pid_file = tmp_path / "timed-out-child.pid"
    script = f"Path({str(pid_file)!r}).write_text(str(os.getpid()))\ntime.sleep(60)\n"
    processor, source = processor_for(tmp_path, script)
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(timeout_seconds=1), processor.identity())
    assert caught.value.code == "document_timeout"
    assert pid_file.is_file()
    assert_process_exited(int(pid_file.read_text()))
    assert_work_clean(processor)


def test_abnormal_child_exit_is_not_a_result(tmp_path: Path) -> None:
    processor, source = processor_for(tmp_path, "raise SystemExit(23)\n")
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(), processor.identity())
    assert caught.value.code == "document_worker_failed"
    assert_work_clean(processor)


def test_partial_child_result_is_rejected(tmp_path: Path) -> None:
    script = WRITE_SUCCESS + dedent(
        """\
        (folder / "result.json").write_text(json.dumps({
            "error": {
                "code": "document_partial_failed",
                "detail": "synthetic partial conversion must be rejected",
            }
        }), encoding="utf-8")
        raise SystemExit(1)
        """
    )
    processor, source = processor_for(tmp_path, script)
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(), processor.identity())
    assert caught.value.code == "document_partial_failed"
    assert_work_clean(processor)


def test_output_above_sixteen_mib_is_rejected(tmp_path: Path) -> None:
    script = WRITE_SUCCESS + dedent(
        """\
        with (folder / "docling-document.json").open("wb") as stream:
            stream.truncate(16 * 1024**2 + 1)
        """
    )
    processor, source = processor_for(tmp_path, script)
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(), processor.identity())
    assert caught.value.code == "document_limit_exceeded"
    assert_work_clean(processor)


@pytest.mark.skipif(os.name != "nt", reason="本机Windows Job Object预算验证")
def test_windows_job_enforces_reduced_memory_budget(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    # 使用同一JobObject预算机制的128MiB测试值，不宣称完成8GiB压力测试。
    monkeypatch.setattr(documents, "MEMORY_LIMIT", 128 * 1024**2)
    script = dedent(
        """\
        time.sleep(0.25)
        try:
            allocation = bytearray(256 * 1024**2)
        except MemoryError:
            error = {"code": "document_memory_limit", "detail": "test memory limit"}
        else:
            error = {"code": "test_memory_budget_not_applied", "detail": "unexpected"}
        (folder / "result.json").write_text(
            json.dumps({"error": error}), encoding="utf-8"
        )
        raise SystemExit(1)
        """
    )
    processor, source = processor_for(tmp_path, script)
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(timeout_seconds=10), processor.identity())
    assert caught.value.code == "document_memory_limit"
    assert_work_clean(processor)


@pytest.mark.skipif(os.name != "nt", reason="本机Windows暂停启动与Job进程树验证")
def test_windows_job_precedes_execution_and_terminates_spawned_tree(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch
) -> None:
    marker = tmp_path / "worker-started"
    worker_pid = tmp_path / "worker.pid"
    launcher_pid = tmp_path / "spawned-launcher.pid"
    descendant_pid = tmp_path / "descendant.pid"
    descendant_code = dedent(
        f"""\
        import os
        import time
        from pathlib import Path
        Path({str(descendant_pid)!r}).write_text(str(os.getpid()))
        print("descendant holds inherited worker log", flush=True)
        time.sleep(60)
        """
    )
    script = dedent(
        f"""\
        import subprocess
        Path({str(marker)!r}).write_text("started")
        Path({str(worker_pid)!r}).write_text(str(os.getpid()))
        descendant = subprocess.Popen(
            [sys.executable, "-c", {descendant_code!r}],
            stdout=sys.stdout,
            stderr=sys.stderr,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        Path({str(launcher_pid)!r}).write_text(str(descendant.pid))
        time.sleep(60)
        """
    )
    processor, source = processor_for(tmp_path, script)
    original_job = documents._WindowsJob
    initial_pids = []

    def delayed_job(process: subprocess.Popen[bytes]):
        time.sleep(0.1)
        assert not marker.exists()
        initial_pids.append(process.pid)
        return original_job(process)

    monkeypatch.setattr(documents, "_WindowsJob", delayed_job)
    with pytest.raises(DocumentError) as caught:
        processor.convert(source, PdfConfig(timeout_seconds=1), processor.identity())
    assert caught.value.code == "document_timeout"
    assert marker.is_file()
    assert len(initial_pids) == 1
    for pid in initial_pids + [
        int(worker_pid.read_text()),
        int(launcher_pid.read_text()),
        int(descendant_pid.read_text()),
    ]:
        assert_process_exited(pid)
    assert_work_clean(processor)
