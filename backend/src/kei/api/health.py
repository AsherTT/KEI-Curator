"""仅检查当前服务进程是否能响应。"""

from typing import Literal

from fastapi import APIRouter
from pydantic import BaseModel

router = APIRouter(tags=["运行状态"])


class HealthStatus(BaseModel):
    status: Literal["ok"] = "ok"
    service: Literal["kei-curator"] = "kei-curator"


@router.get(
    "/health",
    response_model=HealthStatus,
    operation_id="get_health",
    summary="检查服务进程",
    description="仅表示服务能够响应，不代表数据库、采集或 Agent 已就绪。",
)
def get_health() -> HealthStatus:
    return HealthStatus()
