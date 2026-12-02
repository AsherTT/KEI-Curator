"""One task API for the Portal session and authenticated Agent tools."""

import hashlib
from dataclasses import dataclass
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response

from kei.contracts.curator import (
    CuratorAcquireRequest,
    CuratorAdmitRequest,
    CuratorRequest,
    CuratorTask,
)
from kei.modules.curator_access import Caller, CuratorAccess, CuratorError
from kei.modules.curator_tasks import Check, CuratorTasks, evidence_bytes

router = APIRouter(prefix="/curator", tags=["Curator 对话取数"])
_COOKIE = "kei_curator_session"


def access_for(request: Request) -> CuratorAccess:
    return cast(CuratorAccess, request.app.state.curator_access)


def tasks_for(request: Request) -> CuratorTasks:
    return cast(CuratorTasks, request.app.state.curator_tasks)


@dataclass(frozen=True)
class Authenticated:
    caller: Caller
    check: Check


def authenticate(request: Request) -> Authenticated:
    access = access_for(request)
    headers = request.headers.getlist("authorization")
    if len(headers) > 1:
        raise CuratorError(401, "Curator 调用方凭据无效。")
    bearer = headers[0] if headers else None
    cookie = request.cookies.get(_COOKIE)
    caller = access.authorize(bearer, cookie)

    def check() -> None:
        if access.authorize(bearer, cookie) != caller:
            raise CuratorError(403, "Curator 调用方的工作区或授权已改变。")

    return Authenticated(caller, check)


AccessDep = Annotated[CuratorAccess, Depends(access_for)]
TasksDep = Annotated[CuratorTasks, Depends(tasks_for)]
AuthDep = Annotated[Authenticated, Depends(authenticate)]


@router.post("/session", status_code=204, response_class=Response)
def portal_session(request: Request, access: AccessDep) -> Response:
    # LocalAccessMiddleware has already compared Origin with the request host.
    if (
        not request.headers.get("origin")
        or request.headers.get("sec-fetch-site") != "same-origin"
    ):
        raise CuratorError(403, "请从本机 Portal 建立对话。")
    response = Response(status_code=204)
    response.set_cookie(
        _COOKIE,
        access.open_portal(request.cookies.get(_COOKIE)),
        path="/api/v1/curator",
        httponly=True,
        samesite="strict",
        secure=request.url.scheme == "https",
    )
    return response


@router.post("/tasks", operation_id="request_data", response_model=CuratorTask)
async def request_data(
    body: CuratorRequest, tasks: TasksDep, auth: AuthDep
) -> CuratorTask:
    return await tasks.submit(auth.caller, body, auth.check)


@router.get(
    "/tasks/{task_id}", operation_id="get_data_task", response_model=CuratorTask
)
async def get_data_task(task_id: UUID, tasks: TasksDep, auth: AuthDep) -> CuratorTask:
    return await tasks.get(auth.caller, task_id, auth.check)


@router.post(
    "/tasks/{task_id}/admit",
    operation_id="admit_data_source",
    response_model=CuratorTask,
)
async def admit_data_source(
    task_id: UUID, body: CuratorAdmitRequest, tasks: TasksDep, auth: AuthDep
) -> CuratorTask:
    return await tasks.confirm(auth.caller, task_id, body, auth.check)


@router.post(
    "/tasks/{task_id}/acquire",
    operation_id="submit_data_acquisition",
    response_model=CuratorTask,
)
async def submit_data_acquisition(
    task_id: UUID, body: CuratorAcquireRequest, tasks: TasksDep, auth: AuthDep
) -> CuratorTask:
    return await tasks.confirm(auth.caller, task_id, body, auth.check)


@router.post("/tasks/{task_id}/cancel/{step_id}", response_model=CuratorTask)
async def cancel_data_task(
    task_id: UUID, step_id: UUID, tasks: TasksDep, auth: AuthDep
) -> CuratorTask:
    return await tasks.cancel(auth.caller, task_id, step_id, auth.check)


@router.get("/tasks/{task_id}/evidence/{step_id}", response_class=Response)
async def download_data_evidence(
    task_id: UUID,
    step_id: UUID,
    tasks: TasksDep,
    auth: AuthDep,
    sha256: Annotated[str | None, Query(pattern=r"^[a-f0-9]{64}$")] = None,
) -> Response:
    result = await tasks.bundle(
        auth.caller, task_id, step_id, auth.check, sha256=sha256
    )
    body = evidence_bytes(result)
    return Response(
        body,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="kei-curator-{step_id}.json"',
            "X-Content-SHA256": hashlib.sha256(body).hexdigest(),
        },
    )
