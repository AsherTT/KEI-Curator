"""验证隔离标注环境，固定不可静默替换的依赖身份。"""

from __future__ import annotations

import hashlib
import json
from importlib.metadata import version
from pathlib import Path

RUNTIME = Path(__file__).resolve().parent
ROOT = Path("E:/Codex存储/KEICurator-data/runtimes/annotations")
PACKAGES = {"pillow": "13.0.0", "pyyaml": "6.0.3"}


def main() -> None:
    for name, expected in PACKAGES.items():
        if version(name) != expected:
            raise ValueError(f"固定标注依赖版本不一致：{name}")
    manifest = {
        "schema_version": 2,
        "processor_version": "1",
        "runtime_lock_sha256": hashlib.sha256(
            (RUNTIME / "uv.lock").read_bytes()
        ).hexdigest(),
        "packages": PACKAGES,
        "implementation_files_sha256": {
            "annotation-runtime/convert.py": hashlib.sha256(
                (RUNTIME / "convert.py").read_bytes()
            ).hexdigest(),
            "src/kei/processing/image_structure.py": hashlib.sha256(
                (RUNTIME.parent / "src/kei/processing/image_structure.py").read_bytes()
            ).hexdigest(),
        },
    }
    ROOT.mkdir(parents=True, exist_ok=True)
    target = ROOT / "runtime-v2-workspace.json"
    if target.exists():
        if json.loads(target.read_text(encoding="utf-8")) != manifest:
            raise ValueError("现有标注运行清单与固定环境冲突，未覆盖。")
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
