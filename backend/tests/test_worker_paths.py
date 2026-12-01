"""Windows runner code and mutable data have distinct path constraints."""

import os
from pathlib import Path

import pytest

from kei.processing.annotations import AnnotationProcessor
from kei.processing.documents import BACKEND_ROOT, DocumentProcessor
from kei.processing.tables import TableProcessor
from kei.settings import STORAGE, Settings

pytestmark = pytest.mark.skipif(os.name != "nt", reason="Windows path policy")

WORKERS = [
    (DocumentProcessor, "model_root", "document-runtime"),
    (TableProcessor, "manifest_path", "table-runtime"),
    (AnnotationProcessor, "manifest_path", "annotation-runtime"),
]
OUTSIDE_STORAGE = [
    Path("C:/KEICurator-test"),
    Path("E:/通用Agent工作区/runtime/other-project"),
    STORAGE / ".." / "outside-storage",
]
TEST_DATABASE = "postgresql+psycopg://test@127.0.0.1:55433/kei_curator_test"


@pytest.mark.parametrize(("processor", "metadata", "directory"), WORKERS)
def test_worker_accepts_project_code_and_controlled_data(
    processor, metadata, directory
):
    data = STORAGE / "KEICurator-data"
    worker = processor(**{metadata: data / "model-or-manifest", "work_root": data})

    assert worker.runtime_root == BACKEND_ROOT / directory
    assert processor(runtime_root=STORAGE / "test-runtime").runtime_root == (
        STORAGE / "test-runtime"
    )


@pytest.mark.parametrize(("processor", "metadata", "directory"), WORKERS)
def test_only_runtime_may_use_relocated_backend(
    processor, metadata, directory, monkeypatch
):
    backend = Path("E:/通用Agent工作区/projects/KEICurator/backend")
    monkeypatch.setattr("kei.processing.documents.BACKEND_ROOT", backend)
    runtime = backend / directory
    assert processor(runtime_root=runtime).runtime_root == runtime
    with pytest.raises(ValueError, match="运行数据"):
        processor(**{metadata: backend / "model-or-manifest"})
    with pytest.raises(ValueError, match="运行数据"):
        processor(work_root=backend / "work")


@pytest.mark.parametrize(("processor", "metadata", "_directory"), WORKERS)
@pytest.mark.parametrize("outside", OUTSIDE_STORAGE)
def test_worker_rejects_paths_outside_approved_roots(
    processor, metadata, _directory, outside
):
    with pytest.raises(ValueError, match="运行器"):
        processor(runtime_root=outside)
    with pytest.raises(ValueError, match="运行数据"):
        processor(**{metadata: outside})
    with pytest.raises(ValueError, match="运行数据"):
        processor(work_root=outside)


def test_settings_keep_logical_paths_and_accept_the_known_migration():
    logical_data = STORAGE / "KEICurator-data"
    assert Settings(TEST_DATABASE).storage_root == logical_data / "objects"

    moved = Path("E:/通用Agent工作区/runtime/KEICurator-data")
    settings = Settings(
        TEST_DATABASE,
        storage_root=moved / "objects",
        curator_access_file=moved / "config/curator-access.json",
    )
    assert settings.curator_access_file == moved / "config/curator-access.json"


@pytest.mark.parametrize("outside", OUTSIDE_STORAGE)
def test_settings_reject_outside_assets_and_access_files(outside):
    with pytest.raises(ValueError, match="Windows 资产"):
        Settings(TEST_DATABASE, storage_root=outside)
    with pytest.raises(ValueError, match="Curator 授权文件"):
        Settings(TEST_DATABASE, curator_access_file=outside / "access.json")
