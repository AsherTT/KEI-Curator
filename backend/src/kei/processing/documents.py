"""监督离线文档子进程；API和数据库进程不导入Docling或模型。"""

import hashlib
import json
import os
import subprocess
import tempfile
import time
from collections.abc import Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from kei.contracts.processing import PdfConfig
from kei.settings import STORAGE, is_controlled_storage_path, is_on_e_drive

BACKEND_ROOT = Path(__file__).parents[3]
MEMORY_LIMIT = 8 * 1024**3
OUTPUT_LIMIT = 16 * 1024**2


def validate_worker_paths(runtime_root: Path, *storage_paths: Path) -> None:
    if os.name != "nt":
        return
    runtime = runtime_root.resolve()
    if not (
        is_controlled_storage_path(runtime_root)
        or (
            is_on_e_drive(runtime_root)
            and is_on_e_drive(runtime)
            and runtime.is_relative_to(BACKEND_ROOT.resolve())
        )
    ):
        raise ValueError("Windows 运行器须位于 E 盘约定存储区或当前项目 backend 内。")
    if not all(is_controlled_storage_path(path) for path in storage_paths):
        raise ValueError("Windows 运行数据须位于 E 盘约定存储区内。")


@contextmanager
def _temporary_work(root: Path) -> Iterator[str]:
    temporary = tempfile.TemporaryDirectory(dir=root, prefix="pdf-")
    try:
        yield temporary.name
    finally:
        deadline = time.monotonic() + 5
        while True:
            try:
                temporary.cleanup()
                break
            except PermissionError:
                # Job已退出后，Windows仍可能短暂持有继承的文件句柄。
                if os.name != "nt" or time.monotonic() >= deadline:
                    raise
                time.sleep(0.01)


class DocumentError(Exception):
    def __init__(self, code: str, detail: str) -> None:
        super().__init__(detail)
        self.code, self.detail = code, detail


@dataclass
class DocumentResult:
    artifacts: list[tuple[str, str, str, bytes, dict[str, Any]]]
    quality_report: dict[str, Any]
    resources: dict[str, Any]


@contextmanager
def converted_files(
    runtime_root: Path,
    python: Path,
    work_root: Path,
    request: dict[str, Any],
    timeout_seconds: int,
    *,
    entrypoint: str = "convert.py",
) -> Iterator[tuple[Path, dict[str, Any], dict[str, Any]]]:
    """监督两个实际解析器共用的本地进程生命周期，返回尚未清理的结果目录。"""
    work_root.mkdir(parents=True, exist_ok=True)
    with _temporary_work(work_root) as work:
        folder = Path(work)
        (folder / "request.json").write_text(
            json.dumps(request, ensure_ascii=False), encoding="utf-8"
        )
        cache = STORAGE / "工具缓存/KEICurator/documents"
        cache.mkdir(parents=True, exist_ok=True)
        env = {
            key: os.environ[key]
            for key in ("SystemRoot", "WINDIR", "PATH", "SYSTEMDRIVE")
            if key in os.environ
        }
        env.update(
            TEMP=work,
            TMP=work,
            HOME=str(cache),
            USERPROFILE=str(cache),
            XDG_CACHE_HOME=str(cache),
            HF_HOME=str(cache / "hf"),
            HF_HUB_CACHE=str(cache / "hf/hub"),
            TORCH_HOME=str(cache / "torch"),
            HF_HUB_OFFLINE="1",
            TRANSFORMERS_OFFLINE="1",
            HF_HUB_DISABLE_TELEMETRY="1",
            PYTHONUTF8="1",
            PYTHONDONTWRITEBYTECODE="1",
            OMP_NUM_THREADS="2",
            MKL_NUM_THREADS="2",
        )
        with (folder / "worker.log").open("wb") as log:
            process = subprocess.Popen(
                [str(python), str(runtime_root / entrypoint), work],
                cwd=folder,
                env=env,
                stdout=log,
                stderr=log,
                creationflags=(subprocess.CREATE_NO_WINDOW | 0x4)
                if os.name == "nt"
                else 0,  # CREATE_SUSPENDED: 加入Job后才允许执行。
            )
            job = None
            try:
                if os.name == "nt":
                    job = _WindowsJob(process)
                    job.resume(process.pid)
                start = time.monotonic()
                while process.poll() is None:
                    if time.monotonic() - start > timeout_seconds:
                        raise DocumentError(
                            "document_timeout", "文档解析超过执行预算。"
                        )
                    if (folder / "worker.log").stat().st_size > 1024**2:
                        raise DocumentError(
                            "document_limit_exceeded", "解析诊断超出预算。"
                        )
                    time.sleep(0.05)
                peak = job.peak_memory() if job else None
                if process.returncode != 0 and not (folder / "result.json").is_file():
                    raise DocumentError(
                        "document_worker_failed",
                        "文档解析进程异常退出，输入与历史已保留。",
                    )
            finally:
                if job:
                    job.close()
                if process.poll() is None:
                    process.kill()
                process.wait(timeout=10)
        try:
            result = json.loads((folder / "result.json").read_text(encoding="utf-8"))
            if result.get("error"):
                raise DocumentError(result["error"]["code"], result["error"]["detail"])
            if process.returncode != 0:
                raise ValueError("exit")
            yield (
                folder,
                result,
                {
                    "peak_memory_bytes": peak,
                    "memory_limit_bytes": MEMORY_LIMIT if job else None,
                },
            )
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise DocumentError(
                "document_worker_failed", "解析进程返回不完整结果。"
            ) from exc


class DocumentProcessor:
    def __init__(
        self,
        runtime_root: Path | None = None,
        model_root: Path | None = None,
        work_root: Path | None = None,
    ) -> None:
        self.runtime_root = runtime_root or BACKEND_ROOT / "document-runtime"
        self.model_root = model_root or STORAGE / "KEICurator-data/models/docling"
        self.work_root = work_root or STORAGE / "KEICurator-data/document-work"
        self.python = (
            self.runtime_root
            / ".venv"
            / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        )
        validate_worker_paths(self.runtime_root, self.model_root, self.work_root)

    def identity(self) -> str:
        try:
            content = (self.model_root / "bundle.json").read_bytes()
            bundle = json.loads(content)
            lock = (self.runtime_root / "uv.lock").read_bytes()
            if (
                not self.python.is_file()
                or bundle["schema_version"] != 1
                or bundle["docling_version"] != "2.150.0"
                or hashlib.sha256(lock).hexdigest() != bundle["runtime_lock_sha256"]
                or not bundle["files"]
            ):
                raise ValueError("bundle")
            for item in bundle["files"]:
                path = (self.model_root / item["path"]).resolve()
                if not path.is_relative_to(self.model_root.resolve()):
                    raise ValueError("path")
                with path.open("rb") as stream:
                    actual = hashlib.file_digest(stream, "sha256").hexdigest()
                if actual != item["sha256"] or path.stat().st_size != item["bytes"]:
                    raise ValueError("digest")
            return hashlib.sha256(content).hexdigest()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise DocumentError(
                "model_missing", "文档运行环境或固定模型未准备完整，请先准备并校验。"
            ) from exc

    def convert(
        self, input_path: Path, config: PdfConfig, model_revision: str
    ) -> DocumentResult:
        if self.identity() != model_revision:
            raise DocumentError(
                "processor_unavailable", "当前模型与本次运行固定的模型版本不同。"
            )
        request = {
            "input": str(input_path.resolve()),
            "models": str(self.model_root.resolve()),
            "model_revision": model_revision,
            "config": config.model_dump(mode="json"),
        }
        with converted_files(
            self.runtime_root,
            self.python,
            self.work_root,
            request,
            config.timeout_seconds,
        ) as (folder, result, resources):
            artifacts = []
            total = 0
            for name, kind, media in (
                ("docling-document.json", "docling_document", "application/json"),
                ("document.md", "document_text", "text/markdown; charset=utf-8"),
                ("source-map.json", "source_map", "application/json"),
                ("document-quality.json", "document_quality", "application/json"),
            ):
                path = folder / name
                total += path.stat().st_size
                if total > OUTPUT_LIMIT:
                    raise DocumentError(
                        "document_limit_exceeded", "文档派生产物超出预算。"
                    )
                artifacts.append(
                    (name, kind, media, path.read_bytes(), {"scope": "document"})
                )
            return DocumentResult(
                artifacts,
                result["quality_report"],
                {**result["resources"], **resources},
            )


class _WindowsJob:
    """恢复前约束整棵解析进程树的内存；父进程退出时终止整棵树。"""

    def __init__(self, process: subprocess.Popen[bytes]) -> None:
        import ctypes
        from ctypes import wintypes

        class Basic(ctypes.Structure):
            _fields_ = [
                ("ProcessTime", ctypes.c_int64),
                ("JobTime", ctypes.c_int64),
                ("Flags", wintypes.DWORD),
                ("MinWorking", ctypes.c_size_t),
                ("MaxWorking", ctypes.c_size_t),
                ("Active", wintypes.DWORD),
                ("Affinity", ctypes.c_size_t),
                ("Priority", wintypes.DWORD),
                ("Scheduling", wintypes.DWORD),
            ]

        class Extended(ctypes.Structure):
            _fields_ = [
                ("Basic", Basic),
                ("Io", ctypes.c_uint64 * 6),
                ("ProcessMemory", ctypes.c_size_t),
                ("JobMemory", ctypes.c_size_t),
                ("PeakProcess", ctypes.c_size_t),
                ("PeakJob", ctypes.c_size_t),
            ]

        self.ctypes, self.structure = ctypes, Extended
        self.kernel = ctypes.WinDLL("kernel32", use_last_error=True)
        self.kernel.CreateJobObjectW.restype = wintypes.HANDLE
        self.kernel.CreateJobObjectW.argtypes = [ctypes.c_void_p, wintypes.LPCWSTR]
        self.kernel.SetInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
        ]
        self.kernel.AssignProcessToJobObject.argtypes = [
            wintypes.HANDLE,
            wintypes.HANDLE,
        ]
        self.kernel.QueryInformationJobObject.argtypes = [
            wintypes.HANDLE,
            ctypes.c_int,
            ctypes.c_void_p,
            wintypes.DWORD,
            ctypes.c_void_p,
        ]
        self.kernel.CloseHandle.argtypes = [wintypes.HANDLE]
        self.handle = self.kernel.CreateJobObjectW(None, None)
        info = Extended()
        # KILL_ON_JOB_CLOSE | PROCESS_MEMORY | JOB_MEMORY
        info.Basic.Flags = 0x2000 | 0x100 | 0x200
        info.ProcessMemory = MEMORY_LIMIT
        info.JobMemory = MEMORY_LIMIT
        if not self.handle or not self.kernel.SetInformationJobObject(
            self.handle, 9, ctypes.byref(info), ctypes.sizeof(info)
        ):
            self.close()
            raise DocumentError("document_worker_failed", "无法建立文档进程资源限制。")
        # Popen owns the process handle; do not close that handle here.
        if not self.kernel.AssignProcessToJobObject(self.handle, int(process._handle)):  # type: ignore[attr-defined]
            self.close()
            raise DocumentError("document_worker_failed", "无法约束文档解析进程。")

    def resume(self, process_id: int) -> None:
        import ctypes
        from ctypes import wintypes

        class ThreadEntry(ctypes.Structure):
            _fields_ = [
                ("Size", wintypes.DWORD),
                ("Usage", wintypes.DWORD),
                ("ThreadId", wintypes.DWORD),
                ("ProcessId", wintypes.DWORD),
                ("BasePriority", wintypes.LONG),
                ("DeltaPriority", wintypes.LONG),
                ("Flags", wintypes.DWORD),
            ]

        self.kernel.CreateToolhelp32Snapshot.argtypes = [wintypes.DWORD, wintypes.DWORD]
        self.kernel.CreateToolhelp32Snapshot.restype = wintypes.HANDLE
        for name in ("Thread32First", "Thread32Next"):
            getattr(self.kernel, name).argtypes = [
                wintypes.HANDLE,
                self.ctypes.POINTER(ThreadEntry),
            ]
        self.kernel.OpenThread.argtypes = [
            wintypes.DWORD,
            wintypes.BOOL,
            wintypes.DWORD,
        ]
        self.kernel.OpenThread.restype = wintypes.HANDLE
        self.kernel.ResumeThread.argtypes = [wintypes.HANDLE]
        self.kernel.ResumeThread.restype = wintypes.DWORD
        snapshot = self.kernel.CreateToolhelp32Snapshot(0x4, 0)  # TH32CS_SNAPTHREAD
        if not snapshot or snapshot == self.ctypes.c_void_p(-1).value:
            raise DocumentError("document_worker_failed", "无法获取文档进程主线程。")
        try:
            entry = ThreadEntry()
            entry.Size = self.ctypes.sizeof(entry)
            present = self.kernel.Thread32First(snapshot, self.ctypes.byref(entry))
            while present:
                if entry.ProcessId == process_id:
                    thread = self.kernel.OpenThread(0x2, False, entry.ThreadId)
                    if not thread:
                        break
                    try:
                        if self.kernel.ResumeThread(thread) == 1:
                            return
                        break
                    finally:
                        self.kernel.CloseHandle(thread)
                present = self.kernel.Thread32Next(snapshot, self.ctypes.byref(entry))
        finally:
            self.kernel.CloseHandle(snapshot)
        raise DocumentError("document_worker_failed", "无法恢复文档进程主线程。")

    def peak_memory(self) -> int:
        info = self.structure()
        if not self.kernel.QueryInformationJobObject(
            self.handle, 9, self.ctypes.byref(info), self.ctypes.sizeof(info), None
        ):
            return 0
        return int(info.PeakJob)

    def close(self) -> None:
        if self.handle:
            import ctypes
            from ctypes import wintypes

            class Accounting(ctypes.Structure):
                _fields_ = [
                    ("UserTime", ctypes.c_int64),
                    ("KernelTime", ctypes.c_int64),
                    ("PeriodUserTime", ctypes.c_int64),
                    ("PeriodKernelTime", ctypes.c_int64),
                    ("PageFaults", wintypes.DWORD),
                    ("TotalProcesses", wintypes.DWORD),
                    ("ActiveProcesses", wintypes.DWORD),
                    ("TerminatedProcesses", wintypes.DWORD),
                ]

            self.kernel.TerminateJobObject.argtypes = [wintypes.HANDLE, wintypes.UINT]
            try:
                if not self.kernel.TerminateJobObject(self.handle, 1):
                    raise DocumentError(
                        "document_worker_failed", "无法终止文档解析进程树。"
                    )
                deadline = time.monotonic() + 5
                info = Accounting()
                while True:
                    if not self.kernel.QueryInformationJobObject(
                        self.handle, 1, ctypes.byref(info), ctypes.sizeof(info), None
                    ):
                        raise DocumentError(
                            "document_worker_failed", "无法确认文档解析进程树已退出。"
                        )
                    if not info.ActiveProcesses:
                        break
                    if time.monotonic() >= deadline:
                        raise DocumentError(
                            "document_worker_failed", "文档解析进程树未及时退出。"
                        )
                    time.sleep(0.01)
            finally:
                self.kernel.CloseHandle(self.handle)
                self.handle = None
