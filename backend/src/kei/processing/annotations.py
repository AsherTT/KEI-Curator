"""固定标注运行身份；监督检查进程并保存原始证据与质量报告。"""

import hashlib
import json
import os
from pathlib import Path
from typing import Any

from kei.contracts.processing import AnnotationConfig
from kei.contracts.subscriptions import RoboflowFormat
from kei.processing.documents import (
    STORAGE,
    DocumentError,
    DocumentResult,
    converted_files,
)

ANNOTATION_OUTPUT_LIMIT = 64 * 1024**2
ROBOFLOW_INSPECTOR = "roboflow_export.py"


class AnnotationProcessor:
    def __init__(
        self,
        runtime_root: Path | None = None,
        manifest_path: Path | None = None,
        work_root: Path | None = None,
    ) -> None:
        self.runtime_root = (
            runtime_root or Path(__file__).parents[3] / "annotation-runtime"
        )
        self.manifest_path = (
            manifest_path
            or STORAGE / "KEICurator-data/runtimes/annotations/runtime-v2.json"
        )
        self.work_root = work_root or STORAGE / "KEICurator-data/annotation-work"
        self.python = (
            self.runtime_root
            / ".venv"
            / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
        )
        for path in (self.runtime_root, self.manifest_path, self.work_root):
            if os.name == "nt" and not path.resolve().is_relative_to(STORAGE.resolve()):
                raise ValueError("标注运行文件必须保存在E盘约定目录内。")

    def identity(self) -> str:
        try:
            content = self.manifest_path.read_bytes()
            manifest = json.loads(content)
            implementation = {
                "annotation-runtime/convert.py": hashlib.sha256(
                    (self.runtime_root / "convert.py").read_bytes()
                ).hexdigest(),
                "src/kei/processing/image_structure.py": hashlib.sha256(
                    (
                        self.runtime_root.parent
                        / "src/kei/processing/image_structure.py"
                    ).read_bytes()
                ).hexdigest(),
            }
            if (
                not self.python.is_file()
                or manifest["schema_version"] != 2
                or manifest["processor_version"] != "1"
                or hashlib.sha256(
                    (self.runtime_root / "uv.lock").read_bytes()
                ).hexdigest()
                != manifest["runtime_lock_sha256"]
                or manifest["packages"] != {"pillow": "13.0.0", "pyyaml": "6.0.3"}
                or manifest["implementation_files_sha256"] != implementation
            ):
                raise ValueError("runtime")
            return hashlib.sha256(content).hexdigest()
        except (OSError, ValueError, KeyError, TypeError) as exc:
            raise DocumentError(
                "annotation_runtime_missing", "标注运行环境未准备完整，请先准备并校验。"
            ) from exc

    def roboflow_identity(self, base: str | None = None) -> str:
        try:
            implementation = (self.runtime_root / ROBOFLOW_INSPECTOR).read_bytes()
        except OSError:
            raise DocumentError(
                "processor_unavailable", "Roboflow离线标注检查环境缺失。"
            ) from None
        return hashlib.sha256(
            (base or self.identity()).encode() + implementation
        ).hexdigest()

    def inspect_roboflow(
        self, input_path: Path, format_: RoboflowFormat, timeout_seconds: int
    ) -> tuple[bytes, dict[str, Any]]:
        base = self.identity()
        request = {
            "mode": "inventory",
            "format": format_,
            "input": str(input_path.resolve()),
            "runtime_manifest": str(self.manifest_path.resolve()),
            "runtime_sha256": base,
            "roboflow_runtime_sha256": self.roboflow_identity(base),
        }
        with converted_files(
            self.runtime_root,
            self.python,
            input_path.parent / "inspection",
            request,
            timeout_seconds,
            entrypoint=ROBOFLOW_INSPECTOR,
        ) as (folder, result, _):
            inventory = (folder / "export-inventory.json").read_bytes()
            if not 0 < len(inventory) <= 8 * 1024**2:
                raise DocumentError("annotation_invalid", "包成员清单超过预算。")
            return inventory, result["images_by_split"]

    def convert(
        self, input_path: Path, config: AnnotationConfig, runtime_revision: str
    ) -> DocumentResult:
        base = self.identity()
        adapted = bool(config.roboflow_yolo_layout)
        if (self.roboflow_identity(base) if adapted else base) != runtime_revision:
            raise DocumentError("processor_unavailable", "标注环境与本次固定身份不同。")
        request = {
            "input": str(input_path.resolve()),
            "runtime_manifest": str(self.manifest_path.resolve()),
            "runtime_sha256": base,
            "config": config.model_dump(mode="json"),
        }
        if adapted:
            request.update(mode="yolo", roboflow_runtime_sha256=runtime_revision)
        with converted_files(
            self.runtime_root,
            self.python,
            self.work_root,
            request,
            config.timeout_seconds,
            entrypoint=ROBOFLOW_INSPECTOR if adapted else "convert.py",
        ) as (folder, result, resources):
            artifacts = []
            total = 0
            for name, kind in (
                ("detection-dataset.json", "detection_dataset"),
                ("annotation-quality.json", "annotation_quality"),
            ):
                path = folder / name
                total += path.stat().st_size
                if total > ANNOTATION_OUTPUT_LIMIT:
                    raise DocumentError(
                        "annotation_limit_exceeded", "标注派生产物超出预算。"
                    )
                artifacts.append(
                    (
                        name,
                        kind,
                        "application/json",
                        path.read_bytes(),
                        {"scope": "package"},
                    )
                )
            return DocumentResult(
                artifacts,
                result["quality_report"],
                {**result["resources"], **resources},
            )
