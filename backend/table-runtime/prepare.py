"""验证独立 XLSX 环境，创建不可静默替换的固定依赖清单。"""

from __future__ import annotations

import hashlib
import json
from importlib.metadata import version
from pathlib import Path

RUNTIME = Path(__file__).resolve().parent
ROOT = Path("E:/Codex存储/KEICurator-data/runtimes/xlsx")
PACKAGES = {
    "openpyxl": "3.1.5",
    "defusedxml": "0.7.1",
    "et-xmlfile": "2.0.0",
}


def main() -> None:
    for name, expected in PACKAGES.items():
        if version(name) != expected:
            raise ValueError(f"固定 XLSX 依赖版本不一致：{name}")
    manifest = {
        "schema_version": 1,
        "processor_version": "3.1.5",
        "runtime_lock_sha256": hashlib.sha256(
            (RUNTIME / "uv.lock").read_bytes()
        ).hexdigest(),
        "packages": PACKAGES,
    }
    ROOT.mkdir(parents=True, exist_ok=True)
    target = ROOT / "runtime.json"
    if target.exists():
        if json.loads(target.read_text(encoding="utf-8")) != manifest:
            raise ValueError("现有 XLSX 运行清单与固定环境冲突，未覆盖。")
    else:
        with target.open("x", encoding="utf-8", newline="\n") as stream:
            stream.write(
                json.dumps(manifest, ensure_ascii=False, sort_keys=True, indent=2)
                + "\n"
            )
    print(
        json.dumps(
            {
                "runtime_manifest": str(target),
                "runtime_sha256": hashlib.sha256(target.read_bytes()).hexdigest(),
                "packages": PACKAGES,
            },
            ensure_ascii=False,
        )
    )


if __name__ == "__main__":
    main()
