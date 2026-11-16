"""固定XLSX运行环境身份，通过共用监督入口读取单元格证据。"""

import hashlib
import json
import os
from pathlib import Path

from kei.contracts.processing import XlsxConfig
from kei.processing.documents import (
    STORAGE,
    DocumentError,
    DocumentResult,
    converted_files,
)

TABLE_OUTPUT_LIMIT = 64 * 1024**2


class TableProcessor:
    def __init__(
        self,
        runtime_root: Path | None = None,
        manifest_path: Path | None = None,
        work_root: Path | None = None,
    ) -> None:
        self.runtime_root = runtime_root or Path(__file__).parents[3] / "table-runtime"
        self.manifest_path = (
            manifest_path or STORAGE / "KEICurator-data/runtimes/xlsx/runtime.json"
        )
        self.work_root = work_root or STORAGE / "KEICurator-data/table-work"
        self.python = (
            self.runtime_root
            / ".venv"
            / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        )
        for path in (self.runtime_root, self.manifest_path, self.work_root):
            if os.name == "nt" and not path.resolve().is_relative_to(STORAGE.resolve()):
                raise ValueError("表格运行文件必须保存在E盘约定目录内。")

    def identity(self) -> str:
        try:
            content = self.manifest_path.read_bytes()
            manifest = json.loads(content)
            if (
                not self.python.is_file()
                or manifest["schema_version"] != 1
                or manifest["processor_version"] != "3.1.5"
                or hashlib.sha256(
                    (self.runtime_root / "uv.lock").read_bytes()
                ).hexdigest()
                != manifest["runtime_lock_sha256"]
                or manifest["packages"]["openpyxl"] != "3.1.5"
                or manifest["packages"]["defusedxml"] != "0.7.1"
                or manifest["packages"]["et-xmlfile"] != "2.0.0"
            ):
                raise ValueError("runtime")
            return hashlib.sha256(content).hexdigest()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise DocumentError(
                "table_runtime_missing", "表格运行环境未准备完整，请先准备并校验。"
            ) from exc

    def convert(
        self, input_path: Path, config: XlsxConfig, runtime_revision: str
    ) -> DocumentResult:
        if self.identity() != runtime_revision:
            raise DocumentError("processor_unavailable", "表格环境与本次固定身份不同。")
        request = {
            "input": str(input_path.resolve()),
            "runtime_manifest": str(self.manifest_path.resolve()),
            "runtime_sha256": runtime_revision,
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
            for name, kind in (
                ("workbook.json", "workbook_cells"),
                ("table-quality.json", "table_quality"),
            ):
                path = folder / name
                total += path.stat().st_size
                if total > TABLE_OUTPUT_LIMIT:
                    raise DocumentError(
                        "table_limit_exceeded", "表格派生产物超出预算。"
                    )
                artifacts.append(
                    (
                        name,
                        kind,
                        "application/json",
                        path.read_bytes(),
                        {"scope": "workbook"},
                    )
                )
            return DocumentResult(
                artifacts,
                result["quality_report"],
                {**result["resources"], **resources},
            )
