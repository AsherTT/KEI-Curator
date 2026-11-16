"""Prepare the pinned, local Docling model bundle; parsing never calls this script."""

from __future__ import annotations

import hashlib
import json
import logging
import os
import shutil
import sys
from importlib.metadata import distribution, version
from pathlib import Path

RUNTIME = Path(__file__).resolve().parent
DATA = Path("E:/Codex存储/KEICurator-data")
ROOT = DATA / "models/docling"
CACHE = DATA / "cache/document-runtime"
LOG = Path("E:/Codex存储/KEICurator-audits/M3.2/evidence/prepare-models.log")
LAYOUT_REPO = "docling-project/docling-layout-heron"
LAYOUT_REVISION = "8f39ad3c0b4c58e9c2d2c84a38465abf757272d8"
TABLE_REPO = "docling-project/docling-models"
TABLE_REVISION = "fc0f2d45e2218ea24bce5045f58a389aed16dc23"
RAPID_REVISION = "bd941dae09da793e76c6ba15c7aaf40f8424232a"
CDLA_REVISION = "05f5005e2e06ea22c8877ee87ecfcb924c3d2e1c"
REMOTE_FILES = {
    LAYOUT_REPO: (
        LAYOUT_REVISION,
        ("README.md", "config.json", "preprocessor_config.json", "model.safetensors"),
    ),
    TABLE_REPO: (
        TABLE_REVISION,
        (
            "README.md",
            "config.json",
            "model_artifacts/tableformer/accurate/tm_config.json",
            "model_artifacts/tableformer/accurate/tableformer_accurate.safetensors",
        ),
    ),
}
OCR_PATHS = {
    "det": "rapidocr/PP-OCRv6_det_small.onnx",
    "cls": "rapidocr/ch_ppocr_mobile_v2.0_cls_mobile.onnx",
    "rec": "rapidocr/PP-OCRv6_rec_small.onnx",
}
WEIGHT_HASHES = {
    "model.safetensors": (
        "00333a43451945aaf89db8ca9c0a17e75d1537c17db60fdb91aa95f4c7929e0c"
    ),
    "model_artifacts/tableformer/accurate/tableformer_accurate.safetensors": (
        "2a7d6c924b3cd12fb99a09280ca9c33a89c5d60b93253617d2e088c1a40374d9"
    ),
}
MODELS = [
    {
        "name": "layout-heron",
        "repo": LAYOUT_REPO,
        "revision": LAYOUT_REVISION,
        "license": "Apache-2.0",
    },
    {
        "name": "tableformer-accurate",
        "repo": TABLE_REPO,
        "revision": TABLE_REVISION,
        "license": "CDLA-Permissive-2.0",
    },
    {
        "name": "rapidocr-onnx",
        "repo": "RapidAI/RapidOCR",
        "revision": RAPID_REVISION,
        "license": "Apache-2.0",
    },
]


def digest(path: Path) -> str:
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def configure_paths() -> None:
    for name, path in {
        "HF_HOME": CACHE / "huggingface",
        "HF_HUB_CACHE": CACHE / "huggingface/hub",
        "HF_XET_CACHE": CACHE / "huggingface/xet",
        "HF_ASSETS_CACHE": CACHE / "huggingface/assets",
        "TORCH_HOME": CACHE / "torch",
        "DOCLING_CACHE_DIR": CACHE / "docling",
        "XDG_CACHE_HOME": CACHE,
        "TEMP": CACHE / "tmp",
        "TMP": CACHE / "tmp",
    }.items():
        path.mkdir(parents=True, exist_ok=True)
        os.environ[name] = str(path)
    os.environ["HF_HUB_DISABLE_IMPLICIT_TOKEN"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    os.environ["HF_HUB_DISABLE_PROGRESS_BARS"] = "1"


def copy_checked(source: Path, relative: str) -> None:
    target = ROOT / relative
    if target.exists():
        if not target.is_file() or digest(source) != digest(target):
            raise ValueError(f"Conflicting model file: {relative}")
        logging.info("Verified existing %s", relative)
        return
    target.parent.mkdir(parents=True, exist_ok=True)
    with source.open("rb") as reader, target.open("xb") as writer:
        shutil.copyfileobj(reader, writer)
    if digest(source) != digest(target):
        raise ValueError(f"Copied model failed verification: {relative}")
    logging.info("Prepared %s (%d bytes)", relative, target.stat().st_size)


def main() -> None:
    configure_paths()
    LOG.parent.mkdir(parents=True, exist_ok=True)
    logging.basicConfig(
        level=logging.INFO,
        format="%(asctime)s %(message)s",
        handlers=[logging.FileHandler(LOG, encoding="utf-8"), logging.StreamHandler()],
    )
    # Avoid third-party request logs exposing redirected, signed download URLs.
    for logger_name in ("httpx", "httpcore", "huggingface_hub"):
        logging.getLogger(logger_name).setLevel(logging.CRITICAL)
    if version("docling-slim") != "2.150.0" or version("rapidocr") != "3.10.0":
        raise ValueError("Use the locked Docling 2.150.0 / RapidOCR 3.10.0 runtime")
    lock_hash = digest(RUNTIME / "uv.lock")
    expected_paths = (
        {
            f"{repo.replace('/', '--')}/{filename}"
            for repo, (_, filenames) in REMOTE_FILES.items()
            for filename in filenames
        }
        | set(OCR_PATHS.values())
        | {"rapidocr/LICENSE", "licenses/CDLA-Permissive-2.0.txt"}
    )
    fixed_fields = {
        "schema_version": 1,
        "docling_version": "2.150.0",
        "runtime_lock_sha256": lock_hash,
        "packages": {
            name: version(name)
            for name in (
                "docling-slim",
                "docling-core",
                "docling-ibm-models",
                "docling-parse",
                "torch",
                "torchvision",
                "rapidocr",
                "onnxruntime",
                "pypdfium2",
                "transformers",
            )
        },
        "models": MODELS,
        "ocr_paths": OCR_PATHS,
    }
    bundle_path = ROOT / "bundle.json"
    if bundle_path.exists():
        bundle = json.loads(bundle_path.read_text(encoding="utf-8"))
        if any(bundle.get(key) != value for key, value in fixed_fields.items()):
            raise ValueError("Existing bundle has different versions or configuration")
        files = bundle.get("files", [])
        if (
            len(files) != len(expected_paths)
            or {entry["path"] for entry in files} != expected_paths
        ):
            raise ValueError("Existing bundle has an unexpected file inventory")
        for entry in files:
            target = ROOT / entry["path"]
            if (
                not target.is_file()
                or target.stat().st_size != entry["bytes"]
                or digest(target) != entry["sha256"]
            ):
                raise ValueError(
                    f"Existing bundle file is missing or changed: {entry['path']}"
                )
        logging.info(
            "Verified reusable bundle %s sha256=%s", bundle_path, digest(bundle_path)
        )
        return

    import requests
    from huggingface_hub import hf_hub_download

    ROOT.mkdir(parents=True, exist_ok=True)
    for repo, (revision, filenames) in REMOTE_FILES.items():
        for filename in filenames:
            logging.info("Fetching pinned %s/%s @ %s", repo, filename, revision)
            cached = hf_hub_download(repo, filename, revision=revision, token=False)
            if (
                filename in WEIGHT_HASHES
                and digest(Path(cached)) != WEIGHT_HASHES[filename]
            ):
                raise ValueError(
                    f"Downloaded weight failed its pinned SHA-256: {filename}"
                )
            copy_checked(Path(cached), f"{repo.replace('/', '--')}/{filename}")
    rapid = distribution("rapidocr")
    for relative in OCR_PATHS.values():
        copy_checked(
            Path(rapid.locate_file(f"rapidocr/models/{Path(relative).name}")), relative
        )
    copy_checked(
        Path(rapid.locate_file("rapidocr-3.10.0.dist-info/licenses/LICENSE")),
        "rapidocr/LICENSE",
    )
    license_cache = CACHE / "CDLA-Permissive-2.0.txt"
    response = requests.get(
        "https://raw.githubusercontent.com/Community-Data-License-Agreements/Releases/"
        f"{CDLA_REVISION}/CDLA-Permissive-2.0.txt",
        timeout=60,
    )
    response.raise_for_status()
    license_cache.write_bytes(response.content)
    copy_checked(license_cache, "licenses/CDLA-Permissive-2.0.txt")
    bundle = {
        **fixed_fields,
        "files": [
            {
                "path": relative,
                "sha256": digest(ROOT / relative),
                "bytes": (ROOT / relative).stat().st_size,
            }
            for relative in sorted(expected_paths)
        ],
    }
    with bundle_path.open("x", encoding="utf-8", newline="\n") as stream:
        stream.write(
            json.dumps(bundle, ensure_ascii=False, sort_keys=True, indent=2) + "\n"
        )
    logging.info("Created bundle %s sha256=%s", bundle_path, digest(bundle_path))


if __name__ == "__main__":
    try:
        main()
    except Exception as exc:
        logging.error(
            "%s", str(exc) if isinstance(exc, ValueError) else type(exc).__name__
        )
        sys.exit(1)
