"""Dagster launches KEI acquisition work and associates its run with each attempt."""

import os
from collections.abc import Iterator
from contextlib import contextmanager
from uuid import UUID

from dagster import (
    DefaultSensorStatus,
    Definitions,
    OpExecutionContext,
    RunRequest,
    SkipReason,
    in_process_executor,
    job,
    op,
    sensor,
)
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import NullPool

from kei.acquisition.scheduler import AcquisitionDispatcher
from kei.adapters.blobs import BlobStore
from kei.adapters.database import utc_now
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.catalog import Catalog
from kei.settings import Settings


@contextmanager
def dispatcher() -> Iterator[AcquisitionDispatcher]:
    if not os.environ.get("KEI_DATABASE_URL") or not os.environ.get("KEI_STORAGE_ROOT"):
        raise RuntimeError("Dagster 需要显式配置 KEI 数据库和对象目录。")
    settings = Settings.from_env()
    engine = create_engine(
        settings.database_url,
        poolclass=NullPool,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )
    try:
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
        yield AcquisitionDispatcher(acquisitions)
    finally:
        engine.dispose()


@op
def dispatch_acquisition(context: OpExecutionContext) -> None:
    with dispatcher() as work:
        results = work.run(UUID(context.run_id))
    for result in results:
        context.log.info(f"{result.kind} {result.identity} {result.status}")


@job(executor_def=in_process_executor)
def kei_acquisition_tick():
    dispatch_acquisition()


@sensor(
    job=kei_acquisition_tick,
    minimum_interval_seconds=30,
    default_status=DefaultSensorStatus.STOPPED,
)
def kei_acquisition_poll() -> RunRequest | SkipReason:
    with dispatcher() as work:
        if not work.has_work():
            return SkipReason("当前暂无可领取的获取工作。")
    minute = int(utc_now().timestamp() // 60)
    return RunRequest(run_key=str(minute))


defs = Definitions(jobs=[kei_acquisition_tick], sensors=[kei_acquisition_poll])
