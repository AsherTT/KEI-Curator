"""本地人工核对与派生交付入口；API不执行解析任务。"""

from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import FileResponse

from kei.contracts.catalog import Withdrawal
from kei.contracts.releases import (
    PublishRequest,
    ReleaseRead,
    ReviewRead,
    ReviewRequest,
    ReviewTodo,
    RunReleaseState,
)
from kei.modules.releases import Releases

router = APIRouter(tags=["人工核对与派生发布"])


def releases_for(request: Request) -> Releases:
    return cast(Releases, request.app.state.releases)


ReleasesDep = Annotated[Releases, Depends(releases_for)]
IdempotencyKey = Annotated[
    str, Header(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
]


@router.get("/processing-reviews/pending", response_model=list[ReviewTodo])
def pending_reviews(
    releases: ReleasesDep,
    limit: Annotated[int, Query(ge=1, le=20)] = 6,
) -> list[ReviewTodo]:
    return releases.pending(limit)


@router.get("/processing-runs/{run_id}/release-state", response_model=RunReleaseState)
def release_state(run_id: UUID, releases: ReleasesDep) -> RunReleaseState:
    return releases.state(run_id)


@router.post(
    "/processing-attempts/{attempt_id}/reviews",
    response_model=ReviewRead,
    status_code=201,
)
def review(
    attempt_id: UUID,
    data: ReviewRequest,
    idempotency_key: IdempotencyKey,
    releases: ReleasesDep,
) -> ReviewRead:
    return releases.review(attempt_id, data, idempotency_key)


@router.post(
    "/processing-attempts/{attempt_id}/publish",
    response_model=ReleaseRead,
    status_code=201,
)
def publish(
    attempt_id: UUID,
    data: PublishRequest,
    idempotency_key: IdempotencyKey,
    releases: ReleasesDep,
) -> ReleaseRead:
    return releases.publish(attempt_id, data, idempotency_key)


@router.post("/derived-releases/{release_id}/withdraw", response_model=ReleaseRead)
def withdraw(release_id: UUID, data: Withdrawal, releases: ReleasesDep) -> ReleaseRead:
    return releases.withdraw(release_id, data.reason)


@router.get("/assets/{asset_id}/derived-releases", response_model=list[ReleaseRead])
def list_releases(
    asset_id: UUID,
    releases: ReleasesDep,
    limit: Annotated[int, Query(ge=1, le=100)] = 50,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[ReleaseRead]:
    return releases.list(asset_id, limit, offset)


@router.get("/derived-releases/{release_id}/download", response_class=FileResponse)
def download(release_id: UUID, releases: ReleasesDep) -> FileResponse:
    path, release = releases.download(release_id)
    return FileResponse(
        path,
        media_type="application/zip",
        filename=f"derived-{release.id}.zip",
        headers={
            "X-Content-SHA256": release.zip_sha256,
            "X-Content-Type-Options": "nosniff",
        },
    )


@router.get(
    "/processing-artifacts/{artifact_id}/review-content", response_class=FileResponse
)
def review_content(artifact_id: UUID, releases: ReleasesDep) -> FileResponse:
    path, artifact = releases.review_content(artifact_id)
    return FileResponse(
        path,
        media_type="application/octet-stream",
        filename=artifact.name,
        headers={
            "X-Content-SHA256": artifact.content_sha256,
            "X-Content-Type-Options": "nosniff",
            "X-KEI-Content-Purpose": "internal-review",
        },
    )
