"""Function tools for a parent Agent with a trusted, authenticated HTTP client."""

import asyncio
from uuid import UUID

import httpx

from kei.contracts.curator import (
    AcquisitionSchedule,
    CuratorAcquireRequest,
    CuratorAdmitRequest,
    CuratorRequest,
    CuratorTask,
)

_ROOT = "/api/v1/curator/tasks"

FUNCTION_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "request_data",
            "description": (
                "查找已有发布，或用新日期、字段、用途继续取数。有缺口时可返回候选提案。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "message": {
                        "type": "string",
                        "description": "用户的主题、范围和用途，或本轮补充。",
                    }
                },
                "required": ["message"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "get_data_task",
            "description": "仅在用户询问当前任务状态或证据可用性时读取任务。",
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "admit_data_source",
            "description": "仅在用户明确确认所选来源及许可后调用。它不会排队获取。",
            "parameters": {
                "type": "object",
                "properties": {
                    "candidate_id": {"type": "string"},
                    "proposal_sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
                    "license_name": {
                        "type": "string",
                        "minLength": 1,
                        "maxLength": 200,
                    },
                    "usage_notes": {"type": "string", "maxLength": 2000},
                },
                "required": ["candidate_id", "proposal_sha256", "license_name"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "submit_data_acquisition",
            "description": (
                "来源已准入且用户明确同意获取后调用。返回任务进度，待质检发布后交付。"
            ),
            "parameters": {
                "type": "object",
                "properties": {
                    "candidate_id": {"type": "string"},
                    "proposal_sha256": {"type": "string", "pattern": "^[a-f0-9]{64}$"},
                    "schedule": {
                        "type": "string",
                        "enum": ["manual", "daily"],
                        "default": "manual",
                    },
                },
                "required": ["candidate_id", "proposal_sha256"],
                "additionalProperties": False,
            },
        },
    },
    {
        "type": "function",
        "function": {
            "name": "cancel_data_task",
            "description": (
                "仅在用户要求停止当前 Curator 取数时调用。任务和轮次编号由宿主提供。"
            ),
            "parameters": {
                "type": "object",
                "properties": {},
                "additionalProperties": False,
            },
        },
    },
]


async def get_data_task(client: httpx.AsyncClient, task_id: UUID) -> CuratorTask:
    response = await client.get(f"{_ROOT}/{task_id}")
    response.raise_for_status()
    return CuratorTask.model_validate_json(response.content)


async def admit_data_source(
    client: httpx.AsyncClient,
    task_id: UUID,
    candidate_id: str,
    proposal_sha256: str,
    license_name: str,
    *,
    step_id: UUID,
    usage_notes: str | None = None,
) -> CuratorTask:
    body = CuratorAdmitRequest(
        step_id=step_id,
        candidate_id=candidate_id,
        proposal_sha256=proposal_sha256,
        license_name=license_name,
        usage_notes=usage_notes,
    )
    response = await client.post(
        f"{_ROOT}/{task_id}/admit", json=body.model_dump(mode="json")
    )
    response.raise_for_status()
    return CuratorTask.model_validate_json(response.content)


async def submit_data_acquisition(
    client: httpx.AsyncClient,
    task_id: UUID,
    candidate_id: str,
    proposal_sha256: str,
    *,
    step_id: UUID,
    schedule: AcquisitionSchedule = "manual",
) -> CuratorTask:
    body = CuratorAcquireRequest(
        step_id=step_id,
        candidate_id=candidate_id,
        proposal_sha256=proposal_sha256,
        schedule=schedule,
    )
    response = await client.post(
        f"{_ROOT}/{task_id}/acquire", json=body.model_dump(mode="json")
    )
    response.raise_for_status()
    return CuratorTask.model_validate_json(response.content)


async def cancel_data_task(
    client: httpx.AsyncClient, task_id: UUID, step_id: UUID
) -> CuratorTask:
    response = await client.post(f"{_ROOT}/{task_id}/cancel/{step_id}")
    response.raise_for_status()
    return CuratorTask.model_validate_json(response.content)


async def request_data(
    client: httpx.AsyncClient,
    message: str,
    *,
    step_id: UUID,
    task_id: UUID | None = None,
    wait_seconds: float = 8,
) -> CuratorTask:
    """Use the same host-generated step ID when retrying a logical tool call."""
    request = CuratorRequest(step_id=step_id, task_id=task_id, message=message)
    response = await client.post(
        _ROOT, json=request.model_dump(mode="json", exclude_none=True)
    )
    response.raise_for_status()
    task = CuratorTask.model_validate_json(response.content)
    try:
        async with asyncio.timeout(wait_seconds):
            while task.status == "processing" and task.acquisition is None:
                await asyncio.sleep(0.25)
                task = await get_data_task(client, task.id)
    except TimeoutError:
        return task
    return task
