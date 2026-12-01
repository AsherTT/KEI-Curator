"""The task and evidence lifecycle used by Portal and business Agents."""

import asyncio
import hashlib
import json
import logging
from collections.abc import Awaitable, Callable
from datetime import timedelta
from threading import Event
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from kei.adapters.database import CuratorTaskRecord, utc_now
from kei.contracts.curator import (
    CuratorRequest,
    CuratorResult,
    CuratorTask,
    DataNeed,
    ModelUsage,
)
from kei.modules.curator import CuratorEvidence
from kei.modules.curator_access import Caller, CuratorError
from kei.modules.curator_model import ModelError, NeedPlan, merge_need
from kei.modules.knowledge import KnowledgeError

Planner = Callable[[str, DataNeed], Awaitable[tuple[NeedPlan, ModelUsage]]]
Check = Callable[[], None]
_TIMEOUT = "本轮取数超过时间上限，可以继续补充条件或重试。"
_LOG = logging.getLogger(__name__)


class CuratorTasks:
    def __init__(
        self,
        sessions: sessionmaker[Session],
        evidence: CuratorEvidence,
        plan: Planner | None,
        *,
        timeout: float = 60,
        max_turns: int = 12,
        max_model_calls: int = 8,
    ) -> None:
        self.sessions, self.evidence, self.plan = sessions, evidence, plan
        self.timeout, self.max_turns, self.max_model_calls = (
            timeout,
            max_turns,
            max_model_calls,
        )
        self._capacity = asyncio.Semaphore(4)
        self._running: dict[tuple[UUID, UUID], tuple[asyncio.Task[None], Event]] = {}

    @staticmethod
    def _find(
        session: Session, caller: Caller, task_id: UUID, *, lock: bool = False
    ) -> CuratorTaskRecord:
        query = select(CuratorTaskRecord).where(
            CuratorTaskRecord.id == task_id,
            CuratorTaskRecord.project == caller.project,
            CuratorTaskRecord.caller == caller.key,
        )
        row = session.scalar(query.with_for_update() if lock else query)
        if row is None:
            raise CuratorError(404, "该取数任务不存在。")
        return row

    def _begin(
        self, caller: Caller, request: CuratorRequest
    ) -> tuple[CuratorTaskRecord, bool]:
        key = str(request.step_id)
        payload = request.model_dump(
            mode="json", exclude={"task_id", "step_id"}, exclude_unset=True
        )
        digest = hashlib.sha256(
            json.dumps(payload, sort_keys=True).encode()
        ).hexdigest()
        uses_model = int(request.message is not None)
        with self.sessions.begin() as session:
            if request.task_id is None:
                new_id = uuid4()
                created = session.scalar(
                    insert(CuratorTaskRecord)
                    .values(
                        id=new_id,
                        project=caller.project,
                        caller=caller.key,
                        first_step=request.step_id,
                        step_id=request.step_id,
                        submissions={key: digest},
                        model_calls=uses_model,
                        deadline=utc_now() + timedelta(seconds=self.timeout),
                        state="processing",
                        need={},
                    )
                    .on_conflict_do_nothing(constraint="uq_curator_start")
                    .returning(CuratorTaskRecord.id)
                )
                if created is not None:
                    return self._find(session, caller, new_id), True
                task_id = session.scalar(
                    select(CuratorTaskRecord.id).where(
                        CuratorTaskRecord.project == caller.project,
                        CuratorTaskRecord.caller == caller.key,
                        CuratorTaskRecord.first_step == request.step_id,
                    )
                )
                assert task_id is not None
            else:
                task_id = request.task_id
            row = self._find(session, caller, task_id, lock=True)
            if key in row.submissions:
                if row.submissions[key] != digest:
                    raise CuratorError(409, "重试键已用于不同的取数条件。")
                if row.step_id != request.step_id:
                    raise CuratorError(409, "此轮已结束，取数任务已进入后续轮次。")
                return row, False
            if row.state == "processing" and row.deadline > utc_now():
                raise CuratorError(409, "当前一轮正在取数，请等待或停止后再继续。")
            if len(row.submissions) >= self.max_turns:
                raise CuratorError(429, "此任务已达到续答次数上限。")
            if row.model_calls + uses_model > self.max_model_calls:
                raise CuratorError(429, "此任务已达到模型调用上限。")
            row.step_id = request.step_id
            row.submissions = {**row.submissions, key: digest}
            row.model_calls += uses_model
            row.deadline = utc_now() + timedelta(seconds=self.timeout)
            row.state, row.result, row.reason, row.usage = (
                "processing",
                None,
                None,
                None,
            )
        return row, True

    def _finish(
        self,
        caller: Caller,
        running: CuratorTaskRecord,
        need: DataNeed,
        result: CuratorResult | None,
        reason: str | None,
        usage: ModelUsage | None,
    ) -> None:
        with self.sessions.begin() as session:
            row = self._find(session, caller, running.id, lock=True)
            if row.step_id != running.step_id or row.state != "processing":
                return
            if row.deadline <= utc_now():
                result, reason = None, _TIMEOUT
            row.state = "complete" if result else "failed"
            row.reason = reason
            row.usage = usage.model_dump(mode="json") if usage else None
            if result:
                row.need = need.model_dump(mode="json")
                row.result = result.model_dump(mode="json")

    async def _execute(
        self,
        caller: Caller,
        row: CuratorTaskRecord,
        request: CuratorRequest,
        check: Check,
        stop: Event,
    ) -> None:
        def checkpoint() -> None:
            if stop.is_set() or row.deadline <= utc_now():
                raise TimeoutError
            check()

        def resolve(need: DataNeed) -> CuratorResult:
            checkpoint()
            result = self.evidence.resolve(need, checkpoint=checkpoint)
            checkpoint()
            return result

        need = DataNeed.model_validate(row.need)
        usage = None
        result = None
        reason = None
        try:
            async with asyncio.timeout(
                max(0, (row.deadline - utc_now()).total_seconds())
            ):
                async with self._capacity:
                    current = await asyncio.to_thread(self._read, caller, row.id)
                    if current.step_id != row.step_id or current.state != "processing":
                        return
                    checkpoint()
                    if request.message is not None:
                        if self.plan is None:
                            raise ModelError("本机尚未配置 Curator 模型。")
                        plan, usage = await self.plan(request.message, need)
                    else:
                        assert request.requirements is not None
                        plan = NeedPlan(updates=request.requirements)
                    need = merge_need(need, plan.updates, request.message)
                    if plan.question and need.purpose != "external":
                        result = CuratorResult(
                            status="needs_clarification", question=plan.question
                        )
                    else:
                        result = await asyncio.to_thread(resolve, need)
                    checkpoint()
        except TimeoutError:
            result, reason = None, _TIMEOUT
        except (ModelError, KnowledgeError, CuratorError) as exc:
            result, reason = None, str(exc)
            if isinstance(exc, (KnowledgeError, CuratorError)):
                reason = exc.detail
        except Exception as exc:
            result, reason = None, "本轮取数暂时失败，请稍后再试。"
            _LOG.error("Curator turn %s failed (%s)", row.step_id, type(exc).__name__)
        finally:
            stop.set()
        try:
            await asyncio.to_thread(
                self._finish, caller, row, need, result, reason, usage
            )
        except Exception as exc:
            _LOG.error(
                "Curator turn %s could not save (%s)", row.step_id, type(exc).__name__
            )

    def _read(self, caller: Caller, task_id: UUID) -> CuratorTaskRecord:
        with self.sessions() as session:
            return self._find(session, caller, task_id)

    @staticmethod
    def _url(row: CuratorTaskRecord) -> str:
        return f"/api/v1/curator/tasks/{row.id}/evidence/{row.step_id}"

    async def _present(
        self, caller: Caller, row: CuratorTaskRecord, check: Check
    ) -> CuratorTask:
        check()
        task = CuratorTask(
            id=row.id,
            step_id=row.step_id,
            status="processing",
            reason=row.reason,
            remaining_turns=self.max_turns - len(row.submissions),
            remaining_model_calls=self.max_model_calls - row.model_calls,
            usage=ModelUsage.model_validate(row.usage) if row.usage else None,
        )
        if row.state == "processing" and row.deadline <= utc_now():
            task.status, task.reason = "failed", _TIMEOUT
        elif row.state == "cancelled":
            task.status = "cancelled"
        elif row.state == "failed":
            task.status = "failed"
        elif row.result:
            original = CuratorResult.model_validate(row.result)
            try:
                async with asyncio.timeout(self.timeout):
                    result = await asyncio.to_thread(self.evidence.revalidate, original)
                    current = await asyncio.to_thread(self._read, caller, row.id)
            except TimeoutError as exc:
                raise CuratorError(503, "固定证据复核超时，请稍后重试。") from exc
            check()
            if current.step_id != row.step_id:
                raise CuratorError(409, "取数范围已更新，请重新查询任务。")
            task.status, task.result = result.status, result
            if result.evidence and result == original:
                task.evidence_url = self._url(row)
        return task

    async def submit(
        self, caller: Caller, request: CuratorRequest, check: Check
    ) -> CuratorTask:
        row, created = await asyncio.to_thread(self._begin, caller, request)
        if created:
            stop = Event()
            key = (row.id, row.step_id)
            job = asyncio.create_task(self._execute(caller, row, request, check, stop))
            self._running[key] = job, stop
            job.add_done_callback(lambda _: self._running.pop(key, None))
        return await self._present(caller, row, check)

    async def get(self, caller: Caller, task_id: UUID, check: Check) -> CuratorTask:
        return await self._present(
            caller, await asyncio.to_thread(self._read, caller, task_id), check
        )

    def _cancel(
        self, caller: Caller, task_id: UUID, step_id: UUID
    ) -> CuratorTaskRecord:
        with self.sessions.begin() as session:
            row = self._find(session, caller, task_id, lock=True)
            if row.step_id != step_id:
                raise CuratorError(409, "当前取数轮次已变化。")
            if row.state == "processing" and row.deadline > utc_now():
                row.state, row.reason = "cancelled", "已停止本轮取数。"
        return row

    async def cancel(
        self, caller: Caller, task_id: UUID, step_id: UUID, check: Check
    ) -> CuratorTask:
        row = await asyncio.to_thread(self._cancel, caller, task_id, step_id)
        if row.state == "cancelled" and (
            running := self._running.get((task_id, step_id))
        ):
            job, stop = running
            stop.set()
            job.cancel()
        return await self._present(caller, row, check)

    async def bundle(
        self, caller: Caller, task_id: UUID, step_id: UUID, check: Check
    ) -> CuratorResult:
        row = await asyncio.to_thread(self._read, caller, task_id)
        if row.step_id == step_id:
            task = await self._present(caller, row, check)
            if task.evidence_url and task.result:
                return task.result
        raise CuratorError(409, "该轮固定证据当前不可交付。")

    async def close(self) -> None:
        jobs = list(self._running.values())
        for job, stop in jobs:
            stop.set()
            job.cancel()
        await asyncio.gather(*(job for job, _ in jobs), return_exceptions=True)
