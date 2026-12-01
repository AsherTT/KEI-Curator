"""单次官方检查、固定快照获取或恢复；不负责调度及发布。"""

import argparse
import json
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from kei.adapters.blobs import BlobStore
from kei.adapters.leases import LeaseLost
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.catalog import Catalog
from kei.modules.subscriptions import SubscriptionError, Subscriptions
from kei.settings import Settings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="执行/恢复一次来源检查或固定快照获取（非周期调度）"
    )
    parser.add_argument("action", choices=("run", "recover", "fetch", "recover-fetch"))
    parser.add_argument("identity", type=UUID)
    args = parser.parse_args()
    settings = Settings.from_env()
    engine = create_engine(
        settings.database_url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    service = Subscriptions(engine)
    acquisitions = OfficialAcquisitions(
        engine,
        Catalog(
            sessionmaker(engine, expire_on_commit=False),
            BlobStore(settings.storage_root),
            settings.max_upload_bytes,
        ),
        hf_proxy=settings.hf_proxy,
        roboflow_key=settings.roboflow_api_key,
    )
    try:
        status: str
        if args.action in ("run", "recover"):
            check = (
                acquisitions.check(args.identity)
                if args.action == "run"
                else service.recover(args.identity)
            )
            status = check.status
            payload = {
                "check_id": str(check.id),
                "status": status,
                "error_code": check.attempts[-1].error_code,
            }
        else:
            task = (
                acquisitions.execute(args.identity)
                if args.action == "fetch"
                else acquisitions.recover(args.identity)
            )
            status = task.status
            payload = {
                "task_id": str(task.task.id),
                "status": status,
                "error_code": task.attempts[-1].error_code,
                "asset_version_id": (
                    str(task.attempts[-1].asset_version_id)
                    if task.attempts[-1].asset_version_id
                    else None
                ),
            }
        print(json.dumps(payload, ensure_ascii=False))
        return (
            0
            if args.action in ("recover", "recover-fetch") or status == "succeeded"
            else 1
        )
    except SubscriptionError as error:
        print(
            json.dumps(
                {"status": error.status, "detail": error.detail}, ensure_ascii=False
            )
        )
        return 1
    except (LeaseLost, OperationalError):
        print(
            json.dumps(
                {"detail": "数据库暂不可用，保留检查状态供恢复。"}, ensure_ascii=False
            )
        )
        return 1
    finally:
        engine.dispose()


if __name__ == "__main__":
    raise SystemExit(main())
