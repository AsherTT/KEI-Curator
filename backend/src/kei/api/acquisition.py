from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Request

from kei.api.subscriptions import CheckCommand, Limit, Offset
from kei.contracts.subscriptions import AcquisitionRead, AcquisitionSummary
from kei.modules.acquisition import OfficialAcquisitions

router = APIRouter(tags=["固定快照获取"])


def service_for(request: Request) -> OfficialAcquisitions:
    return cast(OfficialAcquisitions, request.app.state.acquisitions)


Service = Annotated[OfficialAcquisitions, Depends(service_for)]


@router.get("/acquisition-tasks", response_model=list[AcquisitionSummary])
def list_acquisitions(
    service: Service,
    limit: Limit = 50,
    offset: Offset = 0,
    subscription_id: UUID | None = None,
    needs_recovery: bool = False,
) -> list[AcquisitionSummary]:
    return service.list_recent(
        limit, offset, subscription_id, needs_recovery=needs_recovery
    )


@router.get("/acquisition-tasks/{task_id}", response_model=AcquisitionRead)
def get_task(task_id: UUID, service: Service) -> AcquisitionRead:
    return service.get(task_id)


@router.post("/acquisition-tasks/{task_id}/acquire", response_model=AcquisitionRead)
def request_acquisition(
    task_id: UUID,
    service: Service,
    command: Annotated[CheckCommand | None, Body()] = None,
) -> AcquisitionRead:
    return service.request(task_id)
