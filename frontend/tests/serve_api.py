"""浏览器测试专用入口，拒绝连接业务库，原件与浏览器产物均在 E 盘。"""

import argparse
from pathlib import Path

import uvicorn
from alembic import command
from alembic.config import Config
from kei.bootstrap import create_app
from kei.settings import Settings
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--reset-test-database", action="store_true")
    parser.add_argument("--port", type=int, default=8012)
    args = parser.parse_args()
    project = Path(__file__).resolve().parents[2]
    values = {}
    config_file = Path("E:/Codex存储/KEICurator-data/config/backend.env")
    for line in config_file.read_text(encoding="utf-8-sig").splitlines():
        if line and not line.startswith("#"):
            key, value = line.split("=", 1)
            values[key] = value
    url = values["KEI_TEST_DATABASE_URL"]
    if make_url(url).database != "kei_curator_test":
        raise RuntimeError("浏览器测试仅允许独立 kei_curator_test 数据库。")
    migration = Config(str(project / "backend/alembic.ini"))
    migration.attributes["database_url"] = url
    command.upgrade(migration, "head")
    if args.reset_test_database:
        engine = create_engine(url, hide_parameters=True)
        with engine.begin() as connection:
            connection.execute(
                text(
                "TRUNCATE document_citations, document_index, "
                "acquisition_attempts, upstream_observations, "
                "acquisition_tasks, "
                    "subscription_check_attempts, subscription_checks, subscriptions, "
                    "derived_releases, processing_reviews, "
                    "processing_artifacts, processing_attempts, processing_runs, "
                    "publication_events, asset_versions, assets, sources RESTART IDENTITY"
                )
            )
        engine.dispose()
        print("已重置独立浏览器测试库，未修改业务库。")
    app = create_app(
        Settings(database_url=url, storage_root=project / ".tmp/m3-ui-browser/objects")
    )
    uvicorn.run(app, host="127.0.0.1", port=args.port, proxy_headers=False)


if __name__ == "__main__":
    main()
