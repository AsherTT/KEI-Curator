"""独立执行一个加工运行，不在HTTP进程中解析或自动发布。"""

import argparse
import json
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import NullPool

from kei.adapters.blobs import BlobStore
from kei.modules.processing import Processing, ProcessingError
from kei.settings import Settings


def main() -> int:
    parser = argparse.ArgumentParser(description="执行或恢复一个固定版本加工运行")
    parser.add_argument("action", choices=("run", "recover"))
    parser.add_argument("run_id", type=UUID)
    args = parser.parse_args()
    settings = Settings.from_env()
    engine = create_engine(
        settings.database_url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    processing = Processing(
        engine, BlobStore(settings.storage_root), settings.max_upload_bytes
    )
    try:
        result = (
            processing.execute(args.run_id)
            if args.action == "run"
            else processing.recover(args.run_id)
        )
        print(
            json.dumps(
                {"run_id": str(result.id), "status": result.status}, ensure_ascii=False
            )
        )
        return 0 if args.action == "recover" or result.status == "succeeded" else 1
    except ProcessingError as exc:
        print(
            json.dumps({"detail": exc.detail, "status": exc.status}, ensure_ascii=False)
        )
        return 1
    except OperationalError:
        print(
            json.dumps(
                {"detail": "数据库暂不可用，保留执行状态供恢复。"}, ensure_ascii=False
            )
        )
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
