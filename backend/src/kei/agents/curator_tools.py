"""Function tools for a parent Agent with a trusted, authenticated HTTP client."""

import asyncio
from uuid import UUID

import httpx

from kei.contracts.curator import CuratorRequest, CuratorTask

_ROOT = "/api/v1/curator/tasks"

FUNCTION_TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "request_data",
            "description": (
                "查找已有发布，或用新日期、字段、用途继续取数。返回固定证据。"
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
]


async def get_data_task(client: httpx.AsyncClient, task_id: UUID) -> CuratorTask:
    response = await client.get(f"{_ROOT}/{task_id}")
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
            while task.status == "processing":
                await asyncio.sleep(0.25)
                task = await get_data_task(client, task.id)
    except TimeoutError:
        return task
    return task
