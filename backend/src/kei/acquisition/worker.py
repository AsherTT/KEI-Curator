"""单次执行或恢复持久检查；当前未接外部连接器，不做下载。"""

import argparse
import json
from uuid import UUID

from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.pool import NullPool

from kei.modules.subscriptions import SubscriptionError, Subscriptions
from kei.settings import Settings


def main() -> int:
    parser = argparse.ArgumentParser(
        description="执行或恢复一个来源检查任务（连接器尚未接入）"
    )
    parser.add_argument("action", choices=("run", "recover"))
    parser.add_argument("check_id", type=UUID)
    args = parser.parse_args()
    settings = Settings.from_env()
    engine = create_engine(
        settings.database_url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    service = Subscriptions(engine)
    try:
        result = (
            service.execute(args.check_id)
            if args.action == "run"
            else service.recover(args.check_id)
        )
        print(
            json.dumps(
                {
                    "check_id": str(result.id),
                    "status": result.status,
                    "error_code": result.attempts[-1].error_code,
                },
                ensure_ascii=False,
            )
        )
        return 0 if args.action == "recover" or result.status == "succeeded" else 1
    except SubscriptionError as error:
        print(
            json.dumps(
                {"status": error.status, "detail": error.detail}, ensure_ascii=False
            )
        )
        return 1
    except OperationalError:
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
