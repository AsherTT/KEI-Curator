"""真实短子进程核对标注适配器，不冒称真实COCO/YOLO解析。"""

import hashlib
import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

from kei.contracts.processing import AnnotationConfig
from kei.processing import annotations
from kei.processing.annotations import AnnotationProcessor
from kei.processing.documents import DocumentError

CONFIG = AnnotationConfig(
    format="coco",
    coco_splits={"train": {"annotations": "annotations.json", "images": "."}},
)
CHILD = """\
request = json.loads((folder/'request.json').read_text(encoding='utf-8'))
assert request['config']['format']=='coco'
report = {'rule_version':'m3-detection-1','validation_status':'failed',
          'error_count':1,'semantic_status':'needs_review','release_eligible':False}
(folder/'detection-dataset.json').write_text('{"raw":"evidence"}',encoding='utf-8')
(folder/'annotation-quality.json').write_text(json.dumps(report),encoding='utf-8')
(folder/'result.json').write_text(json.dumps({'quality_report':report,'resources':{'image_count':1}}),encoding='utf-8')
"""


def implementation_hashes(runtime):
    return {
        "annotation-runtime/convert.py": hashlib.sha256(
            (runtime / "convert.py").read_bytes()
        ).hexdigest(),
        "src/kei/processing/image_structure.py": hashlib.sha256(
            (runtime.parent / "src/kei/processing/image_structure.py").read_bytes()
        ).hexdigest(),
    }


def processor_for(tmp_path, source=CHILD):
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    lock = b"synthetic annotation runtime lock\n"
    (runtime / "uv.lock").write_bytes(lock)
    (runtime / "convert.py").write_text(
        "import json,sys\nfrom pathlib import Path\nfolder=Path(sys.argv[1])\n"
        + source,
        encoding="utf-8",
    )
    shared = tmp_path / "src/kei/processing/image_structure.py"
    shared.parent.mkdir(parents=True)
    shared.write_text("# synthetic shared gate\n", encoding="utf-8")
    manifest = tmp_path / "runtime-v2.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 2,
                "processor_version": "1",
                "runtime_lock_sha256": hashlib.sha256(lock).hexdigest(),
                "packages": {"pillow": "13.0.0", "pyyaml": "6.0.3"},
                "implementation_files_sha256": implementation_hashes(runtime),
            }
        ),
        encoding="utf-8",
    )
    processor = AnnotationProcessor(runtime, manifest, tmp_path / "work")
    processor.python = Path(sys.executable)
    original = tmp_path / "no-suffix-cas-original"
    original.write_bytes(b"synthetic immutable package")
    return processor, original


def test_quality_failure_remains_a_completed_inspection_with_evidence(tmp_path):
    processor, original = processor_for(tmp_path)
    before = original.read_bytes()
    result = processor.convert(original, CONFIG, processor.identity())
    assert [a[0] for a in result.artifacts] == [
        "detection-dataset.json",
        "annotation-quality.json",
    ]
    assert result.quality_report["validation_status"] == "failed"
    assert result.quality_report["release_eligible"] is False
    assert all(a[4] == {"scope": "package"} for a in result.artifacts)
    assert result.resources["image_count"] == 1
    assert original.read_bytes() == before and not list(processor.work_root.iterdir())


def test_annotation_parent_checks_combined_output_budget(tmp_path, monkeypatch):
    processor, original = processor_for(tmp_path)
    monkeypatch.setattr(annotations, "ANNOTATION_OUTPUT_LIMIT", 10)
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, CONFIG, processor.identity())
    assert caught.value.code == "annotation_limit_exceeded"
    assert not list(processor.work_root.iterdir())


def test_annotation_frozen_runtime_cannot_drift(tmp_path):
    processor, original = processor_for(tmp_path)
    revision = processor.identity()
    processor.manifest_path.write_bytes(processor.manifest_path.read_bytes() + b"\n")
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, CONFIG, revision)
    assert caught.value.code == "processor_unavailable"
    assert not processor.work_root.exists()


def test_annotation_missing_package_or_lock_is_unavailable(tmp_path):
    processor, _ = processor_for(tmp_path)
    (processor.runtime_root / "uv.lock").write_bytes(b"changed")
    with pytest.raises(DocumentError) as caught:
        processor.identity()
    assert caught.value.code == "annotation_runtime_missing"


@pytest.mark.parametrize(
    "relative_path", ["runtime/convert.py", "src/kei/processing/image_structure.py"]
)
def test_annotation_implementation_drift_is_rejected_before_execution(
    tmp_path, relative_path
):
    processor, original = processor_for(tmp_path)
    revision = processor.identity()
    path = tmp_path / relative_path
    path.write_bytes(path.read_bytes() + b"\n# changed implementation\n")
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, CONFIG, revision)
    assert caught.value.code == "annotation_runtime_missing"
    assert not processor.work_root.exists()


@pytest.mark.parametrize("change", ["legacy", "missing", "extra"])
def test_annotation_identity_requires_v2_and_exact_implementation_files(
    tmp_path, change
):
    processor, original = processor_for(tmp_path)
    revision = processor.identity()
    manifest = json.loads(processor.manifest_path.read_bytes())
    if change == "legacy":
        manifest["schema_version"] = 1
        del manifest["implementation_files_sha256"]
    elif change == "missing":
        del manifest["implementation_files_sha256"]["annotation-runtime/convert.py"]
    else:
        manifest["implementation_files_sha256"]["unexpected.py"] = "0" * 64
    processor.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, CONFIG, revision)
    assert caught.value.code == "annotation_runtime_missing"
    assert not processor.work_root.exists()


@pytest.mark.parametrize(
    "change", [None, "converter", "shared", "manifest", "legacy", "missing", "extra"]
)
def test_real_annotation_child_checks_frozen_implementation_before_options(
    tmp_path, change
):
    """真实转换脚本+独立进程；仅用发行元数据替身，不冒称图片解析。"""
    processor, _ = processor_for(tmp_path)
    backend = Path(__file__).parents[1]
    converter = processor.runtime_root / "convert.py"
    converter.write_bytes((backend / "annotation-runtime/convert.py").read_bytes())
    shared = tmp_path / "src/kei/processing/image_structure.py"
    shared.write_bytes((backend / "src/kei/processing/image_structure.py").read_bytes())
    manifest = json.loads(processor.manifest_path.read_bytes())
    manifest["implementation_files_sha256"] = implementation_hashes(
        processor.runtime_root
    )
    processor.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
    revision = processor.identity()
    if change in ("converter", "shared"):
        path = converter if change == "converter" else shared
        path.write_bytes(path.read_bytes() + b"\n# changed implementation\n")
    elif change == "manifest":
        processor.manifest_path.write_bytes(
            processor.manifest_path.read_bytes() + b"\n"
        )
    elif change in ("legacy", "missing", "extra"):
        if change == "legacy":
            manifest["schema_version"] = 1
            del manifest["implementation_files_sha256"]
        elif change == "missing":
            del manifest["implementation_files_sha256"]["annotation-runtime/convert.py"]
        else:
            manifest["implementation_files_sha256"]["unexpected.py"] = "0" * 64
        processor.manifest_path.write_text(json.dumps(manifest), encoding="utf-8")
        revision = hashlib.sha256(processor.manifest_path.read_bytes()).hexdigest()
    metadata = tmp_path / "metadata"
    for name, version in (("pillow", "13.0.0"), ("pyyaml", "6.0.3")):
        distribution = metadata / f"{name}-{version}.dist-info"
        distribution.mkdir(parents=True)
        (distribution / "METADATA").write_text(
            f"Metadata-Version: 2.1\nName: {name}\nVersion: {version}\n",
            encoding="utf-8",
        )
    folder = tmp_path / "child"
    folder.mkdir()
    (folder / "request.json").write_text(
        json.dumps(
            {
                "runtime_manifest": str(processor.manifest_path.resolve()),
                "runtime_sha256": revision,
                "config": {},
            }
        ),
        encoding="utf-8",
    )
    env = {
        **os.environ,
        "PYTHONPATH": str(metadata),
        "PYTHONDONTWRITEBYTECODE": "1",
        "PYTHONUTF8": "1",
        "TEMP": str(folder),
        "TMP": str(folder),
    }
    result = subprocess.run(
        [sys.executable, "-B", str(converter), str(folder)],
        cwd=folder,
        env=env,
        capture_output=True,
        timeout=10,
        check=False,
    )
    assert result.returncode == 1, result.stderr.decode("utf-8")
    assert (folder / "result.json").is_file(), result.stderr.decode("utf-8")
    error = json.loads((folder / "result.json").read_bytes())["error"]
    if change is None:
        assert error == {
            "code": "annotation_invalid",
            "detail": "标注格式须为coco或yolo。",
        }
    else:
        assert error["code"] == "processor_unavailable"
    assert not (folder / "detection-dataset.json").exists()
    assert not (folder / "annotation-quality.json").exists()


def test_annotation_prepare_preserves_previous_manifests(tmp_path, monkeypatch):
    processor, _ = processor_for(tmp_path)
    spec = importlib.util.spec_from_file_location(
        "annotation_prepare",
        Path(__file__).parents[1] / "annotation-runtime/prepare.py",
    )
    assert spec is not None and spec.loader is not None
    prepare = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(prepare)
    root = tmp_path / "manifests"
    root.mkdir()
    legacy = root / "runtime.json"
    legacy.write_bytes(b"historical manifest must remain byte-identical\n")
    previous = root / "runtime-v2.json"
    previous.write_bytes(b"previous v2 manifest must remain byte-identical\n")
    before = legacy.read_bytes()
    before_v2 = previous.read_bytes()
    monkeypatch.setattr(prepare, "RUNTIME", processor.runtime_root)
    monkeypatch.setattr(prepare, "ROOT", root)
    monkeypatch.setattr(prepare, "version", prepare.PACKAGES.__getitem__)
    prepare.main()
    target = root / "runtime-v2-workspace.json"
    fixed = target.read_bytes()
    assert json.loads(fixed)["implementation_files_sha256"] == implementation_hashes(
        processor.runtime_root
    )
    prepare.main()
    assert target.read_bytes() == fixed and legacy.read_bytes() == before
    assert previous.read_bytes() == before_v2
    converter = processor.runtime_root / "convert.py"
    converter.write_bytes(converter.read_bytes() + b"\n# changed implementation\n")
    with pytest.raises(ValueError, match="未覆盖"):
        prepare.main()
    assert target.read_bytes() == fixed and legacy.read_bytes() == before
    assert previous.read_bytes() == before_v2


@pytest.mark.parametrize(
    "source",
    [
        "(folder/'result.json').write_text('bad json')",
        "(folder/'result.json').write_text(json.dumps({'quality_report':{},'resources':{}}))",
    ],
)
def test_invalid_annotation_child_result_never_becomes_partial_success(
    tmp_path, source
):
    processor, original = processor_for(tmp_path, source)
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, CONFIG, processor.identity())
    assert caught.value.code == "document_worker_failed"
    assert not list(processor.work_root.iterdir())
