from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Body, Depends, Header, Query, Request
from pydantic import BaseModel, ConfigDict

from kei.acquisition.official import RESOURCES
from kei.contracts.subscriptions import (
    AcquisitionTaskRead,
    OfficialResourceRead,
    SubscriptionCheckRead,
    SubscriptionCreate,
    SubscriptionOptionsRead,
    SubscriptionRead,
    SubscriptionUpdate,
)
from kei.modules.subscriptions import Subscriptions

router = APIRouter(tags=["订阅与上游检查"])


def subscriptions_for(request: Request) -> Subscriptions:
    return cast(Subscriptions, request.app.state.subscriptions)


class CheckCommand(BaseModel):
    """HTTP只允许排队，不能提交连接器结果或检查点。"""

    model_config = ConfigDict(extra="forbid")


SubscriptionDep = Annotated[Subscriptions, Depends(subscriptions_for)]
Key = Annotated[
    str, Header(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
]
Limit = Annotated[int, Query(ge=1, le=100)]
Offset = Annotated[int, Query(ge=0)]


@router.post("/subscriptions", response_model=SubscriptionRead, status_code=201)
def create_subscription(
    data: SubscriptionCreate, idempotency_key: Key, subscriptions: SubscriptionDep
) -> SubscriptionRead:
    return subscriptions.create(data, idempotency_key)


@router.get("/subscriptions", response_model=list[SubscriptionRead])
def list_subscriptions(
    subscriptions: SubscriptionDep, limit: Limit = 50, offset: Offset = 0
) -> list[SubscriptionRead]:
    return subscriptions.list(limit, offset)


@router.get("/subscriptions/options", response_model=SubscriptionOptionsRead)
def subscription_options(subscriptions: SubscriptionDep) -> SubscriptionOptionsRead:
    return SubscriptionOptionsRead(
        official_resources=[
            OfficialResourceRead(
                key=resource.key,
                origin_url=resource.origin_url,
                filename=resource.filename,
                asset_kind=resource.asset_kind,
            )
            for resource in RESOURCES.values()
        ],
        roboflow_configured=subscriptions.roboflow_configured,
    )


@router.get("/subscriptions/{subscription_id}", response_model=SubscriptionRead)
def get_subscription(
    subscription_id: UUID, subscriptions: SubscriptionDep
) -> SubscriptionRead:
    return subscriptions.get(subscription_id)


@router.patch("/subscriptions/{subscription_id}", response_model=SubscriptionRead)
def update_subscription(
    subscription_id: UUID, data: SubscriptionUpdate, subscriptions: SubscriptionDep
) -> SubscriptionRead:
    return subscriptions.update(subscription_id, data)


@router.post(
    "/subscriptions/{subscription_id}/checks",
    response_model=SubscriptionCheckRead,
    status_code=201,
)
def create_check(
    subscription_id: UUID,
    idempotency_key: Key,
    subscriptions: SubscriptionDep,
    command: Annotated[CheckCommand | None, Body()] = None,
) -> SubscriptionCheckRead:
    return subscriptions.create_check(subscription_id, idempotency_key)


@router.get(
    "/subscriptions/{subscription_id}/checks",
    response_model=list[SubscriptionCheckRead],
)
def list_checks(
    subscription_id: UUID,
    subscriptions: SubscriptionDep,
    limit: Limit = 50,
    offset: Offset = 0,
) -> list[SubscriptionCheckRead]:
    return subscriptions.list_checks(subscription_id, limit, offset)


@router.get(
    "/subscriptions/{subscription_id}/acquisition-tasks",
    response_model=list[AcquisitionTaskRead],
)
def list_tasks(
    subscription_id: UUID,
    subscriptions: SubscriptionDep,
    limit: Limit = 50,
    offset: Offset = 0,
) -> list[AcquisitionTaskRead]:
    return subscriptions.list_tasks(subscription_id, limit, offset)


@router.get("/subscription-checks/{check_id}", response_model=SubscriptionCheckRead)
def get_check(check_id: UUID, subscriptions: SubscriptionDep) -> SubscriptionCheckRead:
    return subscriptions.get_check(check_id)


@router.post(
    "/subscription-checks/{check_id}/retry", response_model=SubscriptionCheckRead
)
def retry_check(
    check_id: UUID,
    subscriptions: SubscriptionDep,
    command: Annotated[CheckCommand | None, Body()] = None,
) -> SubscriptionCheckRead:
    return subscriptions.retry(check_id)
