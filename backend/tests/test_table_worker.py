"""真实短子进程核对表格适配边界；不冒称执行真实 XLSX 解析。"""

import hashlib
import json
import sys
from pathlib import Path

import pytest

from kei.contracts.processing import XlsxConfig
from kei.processing import tables
from kei.processing.documents import DocumentError
from kei.processing.tables import TableProcessor


def processor_for(tmp_path: Path, source: str) -> tuple[TableProcessor, Path]:
    runtime = tmp_path / "runtime"
    runtime.mkdir()
    lock = b"synthetic table supervisor lock\n"
    (runtime / "uv.lock").write_bytes(lock)
    (runtime / "convert.py").write_text(
        "import json, sys\nfrom pathlib import Path\n"
        "folder = Path(sys.argv[1])\n" + source,
        encoding="utf-8",
    )
    manifest = tmp_path / "runtime.json"
    manifest.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "processor_version": "3.1.5",
                "runtime_lock_sha256": hashlib.sha256(lock).hexdigest(),
                "packages": {
                    "openpyxl": "3.1.5",
                    "defusedxml": "0.7.1",
                    "et-xmlfile": "2.0.0",
                },
            }
        ),
        encoding="utf-8",
    )
    processor = TableProcessor(runtime, manifest, tmp_path / "work")
    processor.python = Path(sys.executable)
    original = tmp_path / "input-with-no-suffix"
    original.write_bytes(b"unchanged synthetic workbook")
    return processor, original


SUCCESS = """\
request = json.loads((folder / 'request.json').read_text(encoding='utf-8'))
assert request['config']['max_cells'] == 100000
assert request['runtime_sha256']
report = {'rule_version':'m3-xlsx-1','semantic_status':'needs_review'}
(folder/'workbook.json').write_text('{"original":"evidence"}',encoding='utf-8')
(folder/'table-quality.json').write_text(json.dumps(report),encoding='utf-8')
(folder/'result.json').write_text(json.dumps({'quality_report':report,'resources':{'cell_count':1}}),encoding='utf-8')
"""


def test_table_adapter_returns_both_artifacts_and_cleans_workdir(tmp_path):
    processor, original = processor_for(tmp_path, SUCCESS)
    before = original.read_bytes()
    result = processor.convert(original, XlsxConfig(), processor.identity())
    assert [item[0] for item in result.artifacts] == [
        "workbook.json",
        "table-quality.json",
    ]
    assert all(item[4] == {"scope": "workbook"} for item in result.artifacts)
    assert json.loads(result.artifacts[0][3]) == {"original": "evidence"}
    assert result.resources["cell_count"] == 1
    assert original.read_bytes() == before
    assert not list(processor.work_root.iterdir())


def test_table_parent_enforces_combined_output_budget(tmp_path, monkeypatch):
    processor, original = processor_for(tmp_path, SUCCESS)
    monkeypatch.setattr(tables, "TABLE_OUTPUT_LIMIT", 10)
    with pytest.raises(DocumentError, match="预算") as caught:
        processor.convert(original, XlsxConfig(), processor.identity())
    assert caught.value.code == "table_limit_exceeded"
    assert not list(processor.work_root.iterdir())


def test_table_runtime_identity_rejects_lock_drift_before_child(tmp_path):
    processor, original = processor_for(
        tmp_path, "raise AssertionError('must not start')"
    )
    revision = processor.identity()
    (processor.runtime_root / "uv.lock").write_bytes(b"changed")
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, XlsxConfig(), revision)
    assert caught.value.code == "table_runtime_missing"
    assert not processor.work_root.exists()


def test_table_runtime_identity_drift_cannot_replace_queued_revision(tmp_path):
    processor, original = processor_for(
        tmp_path, "raise AssertionError('must not start')"
    )
    revision = processor.identity()
    manifest = processor.manifest_path.read_text(encoding="utf-8")
    processor.manifest_path.write_text(manifest + "\n", encoding="utf-8")
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, XlsxConfig(), revision)
    assert caught.value.code == "processor_unavailable"
    assert not processor.work_root.exists()


@pytest.mark.parametrize(
    "source",
    [
        "(folder/'result.json').write_text('not json')",
        "(folder/'result.json').write_text(json.dumps({'quality_report':{},'resources':{}}))",
    ],
)
def test_table_invalid_child_output_has_no_partial_success(tmp_path, source):
    processor, original = processor_for(tmp_path, source)
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, XlsxConfig(), processor.identity())
    assert caught.value.code == "document_worker_failed"
    assert not list(processor.work_root.iterdir())


def test_table_child_error_is_explicit_and_workdir_is_cleaned(tmp_path):
    processor, original = processor_for(
        tmp_path,
        "(folder/'result.json').write_text(json.dumps({'error':{'code':'table_invalid','detail':'原件损坏'}}),encoding='utf-8')\n"
        "raise SystemExit(1)",
    )
    with pytest.raises(DocumentError) as caught:
        processor.convert(original, XlsxConfig(), processor.identity())
    assert caught.value.code == "table_invalid"
    assert not list(processor.work_root.iterdir())
