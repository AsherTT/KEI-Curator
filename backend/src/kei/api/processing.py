from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request

from kei.contracts.processing import ProcessingRequest, ProcessingRunRead
from kei.modules.processing import Processing

router = APIRouter(tags=["加工与血缘"])


def processing_for(request: Request) -> Processing:
    return cast(Processing, request.app.state.processing)


ProcessingDep = Annotated[Processing, Depends(processing_for)]


@router.post(
    "/versions/{version_id}/processing-runs",
    response_model=ProcessingRunRead,
    status_code=201,
)
def create_processing_run(
    version_id: UUID,
    data: ProcessingRequest,
    idempotency_key: Annotated[
        str, Header(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    ],
    processing: ProcessingDep,
) -> ProcessingRunRead:
    return processing.create(version_id, data, idempotency_key)


@router.get(
    "/versions/{version_id}/processing-runs", response_model=list[ProcessingRunRead]
)
def list_processing_runs(
    version_id: UUID,
    processing: ProcessingDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ProcessingRunRead]:
    return processing.list(version_id, limit, offset)


@router.get("/processing-runs/{run_id}", response_model=ProcessingRunRead)
def get_processing_run(run_id: UUID, processing: ProcessingDep) -> ProcessingRunRead:
    return processing.get(run_id)


@router.post("/processing-runs/{run_id}/retry", response_model=ProcessingRunRead)
def retry_processing_run(run_id: UUID, processing: ProcessingDep) -> ProcessingRunRead:
    return processing.retry(run_id)
