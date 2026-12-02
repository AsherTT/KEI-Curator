"""The task and evidence lifecycle used by Portal and business Agents."""

import asyncio
import hashlib
import json
import logging
import re
from collections.abc import Awaitable, Callable
from datetime import timedelta
from threading import Event
from uuid import UUID, uuid4

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.orm import Session, sessionmaker

from kei.adapters.database import CuratorTaskRecord, utc_now
from kei.contracts.curator import (
    AcquisitionProgress,
    CuratorAcquireRequest,
    CuratorAdmitRequest,
    CuratorRequest,
    CuratorResult,
    CuratorTask,
    CuratorTurn,
    DataNeed,
    InvestigationCandidate,
    InvestigationResult,
    ModelUsage,
    TurnAction,
    TurnStatus,
)
from kei.modules.curator import CuratorEvidence
from kei.modules.curator_access import Caller, CuratorError
from kei.modules.curator_acquisition import (
    AcquisitionLink,
    CuratorAcquisition,
    acquisition_progress,
    bound_candidate,
    require_source,
)
from kei.modules.curator_investigation import (
    CuratorInvestigation,
    actionable,
    digest,
    read_investigation,
)
from kei.modules.curator_model import ModelError, NeedPlan, merge_need
from kei.modules.knowledge import KnowledgeError

Planner = Callable[[str, DataNeed], Awaitable[tuple[NeedPlan, ModelUsage]]]
Check = Callable[[], None]
_TIMEOUT = "本轮取数超过时间上限，可以继续补充条件或重试。"
_LOG = logging.getLogger(__name__)
_PROGRESS = re.compile(
    r"(?:请问|请告诉我|帮我查一下)?(?:现在|目前)?(?:这个|这个任务的|任务的?)?"
    r"(?:(?:获取|取数|下载)?(?:进度|状态)(?:怎么样|如何|怎样|呢|是什么)?"
    r"|到哪一步了?|(?:获取|取数|下载|完成)(?:好了|完了|了吗|了没|好了吗|完了吗))"
    r"[呢吗啊？?。！!]*"
    r"|(?:what(?:'s| is) (?:the )?(?:task )?(?:status|progress)|status update)\??",
    re.I,
)
_SOURCE_URL = re.compile(r"https?://[^\s，。！？、<>]+", re.I)
_DATASET_NAME = re.compile(
    r"(?:数据集|来源|仓库|改用|换成|dataset|repo|hugging\s*face|roboflow|switch to)"
    r"\s*[:：]?\s*([a-z0-9_.-]+/[a-z0-9_.-]+)\b",
    re.I | re.A,
)


def evidence_bytes(result: CuratorResult) -> bytes:
    return (result.model_dump_json(indent=2) + "\n").encode()


def _turn(
    step_id: UUID,
    action: TurnAction,
    text: str,
    status: TurnStatus,
    summary: str | None = None,
) -> dict[str, object]:
    return CuratorTurn(
        step_id=step_id,
        action=action,
        text=text,
        status=status,
        summary=summary,
        created_at=utc_now(),
    ).model_dump(mode="json")


def _complete_turn(
    row: CuratorTaskRecord,
    status: TurnStatus,
    summary: str | None,
    step_id: UUID | None = None,
) -> None:
    key = str(step_id or row.step_id)
    row.turns = [
        turn | {"status": status, "summary": summary}
        if turn["step_id"] == key and turn["action"] == "message"
        else turn
        for turn in row.turns
    ]


def _message_count(row: CuratorTaskRecord) -> int:
    return sum(":" not in key for key in row.submissions)


def _pending_followup(row: CuratorTaskRecord) -> bool:
    return bool(
        row.state in ("complete", "cancelled")
        and row.turns
        and row.turns[-1]["status"] == "processing"
        and row.turns[-1]["step_id"] != str(row.step_id)
    )


def _new_source(row: CuratorTaskRecord, message: str, previous: DataNeed) -> str | None:
    hints = _SOURCE_URL.findall(message) + _DATASET_NAME.findall(message)
    if not hints:
        return None
    known = {previous.query, *_SOURCE_URL.findall(previous.query)}
    if row.acquisition:
        selected = bound_candidate(
            read_investigation(row.investigation),
            AcquisitionLink.model_validate(row.acquisition),
        )
        if selected:
            known.add(selected.origin_url or "")
            target = selected.target
            if target and target.kind == "huggingface":
                known.update(
                    (
                        target.repo_id,
                        f"{selected.origin_url}/blob/{target.revision}/{target.path}",
                    )
                )
            if target and target.kind == "roboflow" and selected.upstream_revision:
                version = selected.upstream_revision.removeprefix("rf-version-")
                known.add(f"{selected.origin_url}/dataset/{version}")
    return next((hint for hint in hints if hint not in known), None)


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
        investigation: CuratorInvestigation | None = None,
        acquisition: CuratorAcquisition | None = None,
    ) -> None:
        self.sessions, self.evidence, self.plan = sessions, evidence, plan
        self.investigation, self.acquisition = investigation, acquisition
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
        turn = _turn(
            request.step_id,
            "message",
            request.message
            or json.dumps(payload.get("requirements", {}), ensure_ascii=False)[:2000],
            "processing",
        )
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
                        turns=[turn],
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
            if f"admit:{key}" in row.submissions or f"acquire:{key}" in row.submissions:
                raise CuratorError(409, "重试键已用于其他确认动作。")
            if key in row.submissions:
                if row.submissions[key] == f"{row.step_id}:{digest}":
                    return row, False
                if row.submissions[key].split(":")[-1] != digest:
                    raise CuratorError(409, "重试键已用于不同的取数条件。")
                if row.step_id != request.step_id:
                    raise CuratorError(409, "此轮已结束，取数任务已进入后续轮次。")
                return row, False
            pending = _pending_followup(row)
            if (row.state == "processing" or pending) and row.deadline > utc_now():
                raise CuratorError(409, "当前一轮正在取数，请等待或停止后再继续。")
            if _message_count(row) >= self.max_turns:
                raise CuratorError(429, "此任务已达到续答次数上限。")
            bound = row.state in ("complete", "cancelled") and (
                row.acquisition or row.investigation
            )
            if bound and _PROGRESS.fullmatch(request.message or ""):
                uses_model = 0
            if row.model_calls + uses_model > self.max_model_calls:
                raise CuratorError(429, "此任务已达到模型调用上限。")
            if row.state == "processing":
                _complete_turn(row, "failed", _TIMEOUT)
            elif pending:
                _complete_turn(row, "failed", _TIMEOUT, UUID(row.turns[-1]["step_id"]))
            fingerprint = f"{row.step_id}:{digest}" if bound else digest
            row.submissions = {**row.submissions, key: fingerprint}
            row.turns = [*row.turns, turn]
            row.model_calls += uses_model
            row.deadline = utc_now() + timedelta(seconds=self.timeout)
            if bound:
                return row, True
            row.step_id = request.step_id
            row.acquisition = None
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
        investigation: InvestigationResult | None,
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
            row.investigation = (
                investigation.model_dump(mode="json")
                if investigation and result
                else None
            )
            summary = reason
            if result is not None:
                summary = result.question or (
                    investigation.summary if investigation else None
                )
                if not summary:
                    summary = (
                        " ".join(result.gaps)
                        or f"找到 {len(result.evidence)} 项固定证据。"
                    )
            _complete_turn(row, result.status if result else "failed", summary)

    async def _execute(
        self,
        caller: Caller,
        row: CuratorTaskRecord,
        request: CuratorRequest,
        check: Check,
        stop: Event,
        planned: tuple[NeedPlan, ModelUsage | None] | None = None,
    ) -> None:
        def checkpoint() -> None:
            if stop.is_set() or row.deadline <= utc_now():
                raise TimeoutError
            check()

        def resolve(need: DataNeed) -> tuple[CuratorResult, InvestigationResult | None]:
            checkpoint()
            result = self.evidence.resolve(need, checkpoint=checkpoint)
            investigation = None
            if (
                self.investigation
                and result.status in ("no_results", "partial")
                and need.purpose != "external"
            ):
                hints = f"{need.query} {request.message or ''}"
                if need.query == row.need.get("query") and need.kind == row.need.get(
                    "kind"
                ):
                    previous = read_investigation(row.investigation)
                    if previous and not any(
                        site in hints.casefold()
                        for site in ("huggingface.co", "universe.roboflow.com")
                    ):
                        for candidate in previous.candidates:
                            if (
                                candidate.connector_kind == "huggingface"
                                and candidate.target
                            ):
                                target = candidate.target
                                if target.kind == "huggingface":
                                    hints += (
                                        f" {candidate.origin_url}/blob/"
                                        f"{target.revision}/{target.path}"
                                    )
                            elif (
                                candidate.connector_kind == "roboflow"
                                and candidate.upstream_revision
                            ):
                                version = candidate.upstream_revision.removeprefix(
                                    "rf-version-"
                                )
                                hints += f" {candidate.origin_url}/dataset/{version}"
                investigation = self.investigation.investigate(
                    need, hints, checkpoint, step_id=row.step_id
                )
                if (
                    investigation
                    and result.status == "no_results"
                    and any(map(actionable, investigation.candidates))
                ):
                    result.status = "needs_authorization"
            checkpoint()
            return result, investigation

        need = DataNeed.model_validate(row.need)
        usage = None
        result = None
        reason = None
        investigation = None
        try:
            async with asyncio.timeout(
                max(0, (row.deadline - utc_now()).total_seconds())
            ):
                async with self._capacity:
                    current = await asyncio.to_thread(self._read, caller, row.id)
                    if current.step_id != row.step_id or current.state != "processing":
                        return
                    checkpoint()
                    if planned is not None:
                        plan, usage = planned
                    elif request.message is not None:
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
                        result, investigation = await asyncio.to_thread(resolve, need)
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
                self._finish, caller, row, need, result, reason, usage, investigation
            )
        except Exception as exc:
            _LOG.error(
                "Curator turn %s could not save (%s)", row.step_id, type(exc).__name__
            )

    def _read(self, caller: Caller, task_id: UUID) -> CuratorTaskRecord:
        with self.sessions() as session:
            return self._find(session, caller, task_id)

    @staticmethod
    def _url(row: CuratorTaskRecord, sha256: str | None = None) -> str:
        url = f"/api/v1/curator/tasks/{row.id}/evidence/{row.step_id}"
        return f"{url}?sha256={sha256}" if sha256 else url

    def _resolve_acquisition(
        self,
        link: AcquisitionLink,
        need: DataNeed,
        candidate: InvestigationCandidate | None,
    ) -> tuple[AcquisitionProgress, CuratorResult | None]:
        releases = self.evidence.knowledge.releases
        with self.sessions() as session:
            session.connection(execution_options={"isolation_level": "REPEATABLE READ"})
            progress, publication = acquisition_progress(
                session, link, need, releases, candidate
            )
        if publication is None:
            return progress, None
        try:
            result = self.evidence.resolve(need, publication=publication)
        except KnowledgeError as exc:
            if exc.status != 422:
                raise
            result = CuratorResult(status="no_results", gaps=[exc.detail])
        if result.evidence and self.evidence.revalidate(result) == result:
            with self.sessions() as session:
                current, target = acquisition_progress(
                    session, link, need, releases, candidate
                )
            if target == publication:
                current.phase = "published_deliverable"
                current.status_detail = "已核对正式发布和固定证据，可下载。"
                return current, result
            return current, None
        detail = "已发布内容当前无法通过所需范围、许可或字节完整性核验。"
        progress.phase, progress.status_detail, progress.blocked_reason = (
            "quality_blocked",
            detail,
            detail,
        )
        gaps = result.gaps if not result.evidence else ["固定证据已失去访问条件。"]
        return progress, CuratorResult(status="no_results", gaps=gaps)

    async def _present(
        self,
        caller: Caller,
        row: CuratorTaskRecord,
        check: Check,
        *,
        queued: bool = False,
    ) -> CuratorTask:
        check()
        task = CuratorTask(
            id=row.id,
            step_id=row.step_id,
            status="processing",
            reason=row.reason,
            remaining_turns=self.max_turns - _message_count(row),
            remaining_model_calls=self.max_model_calls - row.model_calls,
            usage=ModelUsage.model_validate(row.usage) if row.usage else None,
            need=DataNeed.model_validate(row.need),
            turns=[CuratorTurn.model_validate(turn) for turn in row.turns],
        )
        link = (
            AcquisitionLink.model_validate(row.acquisition) if row.acquisition else None
        )
        if row.state != "processing":
            task.investigation = read_investigation(row.investigation)
        candidate = bound_candidate(task.investigation, link) if link else None
        if task.investigation is not None and link is None:
            cancelled = (
                next((t for t in reversed(task.turns) if t.action == "cancel"), None)
                if row.state == "cancelled"
                else None
            )
            task.acquisition = AcquisitionProgress(
                phase="cancelled" if cancelled else "awaiting_admission",
                proposal_sha256=task.investigation.proposal_sha256,
                status_detail=row.reason or task.investigation.summary,
                cancelled_at=cancelled.created_at if cancelled else None,
            )
        if _pending_followup(row) and row.deadline <= utc_now():
            task.turns[-1].status, task.turns[-1].summary = "failed", _TIMEOUT
        if row.state == "processing" and row.deadline <= utc_now():
            task.status, task.reason = "failed", _TIMEOUT
            if task.turns and task.turns[-1].status == "processing":
                task.turns[-1].status, task.turns[-1].summary = "failed", _TIMEOUT
        elif row.state == "cancelled":
            task.status = "cancelled"
            if link:
                task.acquisition, _ = await asyncio.to_thread(
                    self._read_progress, link, task.need, candidate
                )
        elif row.state == "failed":
            task.status = "failed"
        elif queued and link:
            task.acquisition = AcquisitionProgress.model_validate(link.model_dump())
        elif link and link.check_id:
            try:
                async with asyncio.timeout(self.timeout):
                    progress, result = await asyncio.to_thread(
                        self._resolve_acquisition, link, task.need, candidate
                    )
                    current = await asyncio.to_thread(self._read, caller, row.id)
            except TimeoutError as exc:
                raise CuratorError(503, "固定证据复核超时，请稍后重试。") from exc
            check()
            if current.step_id != row.step_id or current.state != row.state:
                raise CuratorError(409, "取数范围已更新，请重新查询任务。")
            task.acquisition = progress
            task.reason = progress.blocked_reason
            task.result = result
            if progress.phase == "published_deliverable" and result:
                task.status = result.status
                task.evidence_url = self._url(
                    row, hashlib.sha256(evidence_bytes(result)).hexdigest()
                )
            elif progress.blocked_reason:
                task.status = result.status if result else "failed"
        elif row.result:
            original = CuratorResult.model_validate(row.result)
            try:
                async with asyncio.timeout(self.timeout):
                    result = await asyncio.to_thread(self.evidence.revalidate, original)
                    if link:
                        task.acquisition, _ = await asyncio.to_thread(
                            self._read_progress, link, task.need, candidate
                        )
                    current = await asyncio.to_thread(self._read, caller, row.id)
            except TimeoutError as exc:
                raise CuratorError(503, "固定证据复核超时，请稍后重试。") from exc
            check()
            if current.step_id != row.step_id or current.state != row.state:
                raise CuratorError(409, "取数范围已更新，请重新查询任务。")
            if (
                result.status == "needs_authorization"
                and task.investigation
                and not any(map(actionable, task.investigation.candidates))
            ):
                result.status = "no_results"
            task.status, task.result = result.status, result
            if task.acquisition and task.acquisition.blocked_reason:
                task.status, task.reason = "failed", task.acquisition.blocked_reason
                task.result = None
            elif result.evidence and result == original:
                task.evidence_url = self._url(row)
        return task

    def _read_progress(
        self,
        link: AcquisitionLink,
        need: DataNeed,
        candidate: InvestigationCandidate | None,
    ) -> tuple[AcquisitionProgress, UUID | None]:
        with self.sessions() as session:
            return acquisition_progress(
                session, link, need, self.evidence.knowledge.releases, candidate
            )

    def _confirm(
        self,
        caller: Caller,
        task_id: UUID,
        data: CuratorAdmitRequest | CuratorAcquireRequest,
        check: Check,
    ) -> tuple[CuratorTaskRecord, bool]:
        is_admit = isinstance(data, CuratorAdmitRequest)
        if not (caller.allow_admit if is_admit else caller.allow_acquire):
            raise CuratorError(403, "当前调用方没有本项确认权限。")
        if self.acquisition is None:
            raise CuratorError(503, "本机尚未配置受控获取。")
        action: TurnAction = "admit" if is_admit else "acquire"
        step = str(data.step_id)
        key = f"{action}:{step}"
        fingerprint = digest(data.model_dump(mode="json", exclude={"step_id"}))
        with self.sessions.begin() as session:
            row = self._find(session, caller, task_id, lock=True)
            check()
            investigation = read_investigation(row.investigation)
            if (
                row.state != "complete"
                or (_pending_followup(row) and row.deadline > utc_now())
                or row.need.get("purpose") != "internal"
                or investigation is None
                or investigation.proposal_sha256 != data.proposal_sha256
            ):
                raise CuratorError(
                    409, "当前调查提案已失效或用途未获授权，请重新查询。"
                )
            candidate = next(
                (
                    item
                    for item in investigation.candidates
                    if item.candidate_id == data.candidate_id
                ),
                None,
            )
            if candidate is None or not actionable(candidate):
                raise CuratorError(409, "所选候选不存在或当前存在准入阻断。")
            other = "acquire" if is_admit else "admit"
            if step in row.submissions or f"{other}:{step}" in row.submissions:
                raise CuratorError(409, "重试键已用于其他轮次或动作。")
            link = (
                AcquisitionLink.model_validate(row.acquisition)
                if row.acquisition
                else None
            )
            if link and (
                link.candidate_id != data.candidate_id
                or link.proposal_sha256 != data.proposal_sha256
            ):
                raise CuratorError(409, "本提案已有其他准入来源，请更新需求后再选择。")
            if link and (is_admit or link.check_id):
                last = next(
                    (turn for turn in reversed(row.turns) if turn["action"] == action),
                    None,
                )
                if (
                    last
                    and row.submissions.get(f"{action}:{last['step_id']}")
                    == fingerprint
                    and row.submissions.get(key, fingerprint) == fingerprint
                ):
                    require_source(session, link, candidate)
                    return row, False
                raise CuratorError(409, "本提案已确认，重复提交的确认内容不同。")
            if key in row.submissions:
                raise CuratorError(409, "重试键已用于先前的确认动作。")
            if isinstance(data, CuratorAdmitRequest):
                link = self.acquisition.admit(session, candidate, data)
                text = f"确认来源准入：{candidate.title} · {data.license_name}"
            else:
                if link is None:
                    raise CuratorError(409, "请先确认所选来源准入。")
                link = self.acquisition.acquire(session, row.id, link, candidate, data)
                text = f"提交受控获取：{candidate.title}"
            check()
            row.step_id = data.step_id
            row.acquisition = link.model_dump(mode="json", exclude_none=True)
            row.submissions = {**row.submissions, key: fingerprint}
            row.turns = [
                *row.turns,
                _turn(data.step_id, action, text, link.phase, link.status_detail),
            ]
        return row, True

    async def confirm(
        self,
        caller: Caller,
        task_id: UUID,
        data: CuratorAdmitRequest | CuratorAcquireRequest,
        check: Check,
    ) -> CuratorTask:
        row, created = await asyncio.to_thread(
            self._confirm, caller, task_id, data, check
        )
        return await self._present(
            caller,
            row,
            check,
            queued=created and isinstance(data, CuratorAcquireRequest),
        )

    def _settle_followup(
        self,
        caller: Caller,
        original: CuratorTaskRecord,
        step_id: UUID,
        status: TurnStatus,
        summary: str | None,
        *,
        changed: bool = False,
    ) -> CuratorTaskRecord:
        with self.sessions.begin() as session:
            row = self._find(session, caller, original.id, lock=True)
            if (
                row.step_id != original.step_id
                or not _pending_followup(row)
                or row.turns[-1]["step_id"] != str(step_id)
            ):
                raise CuratorError(409, "当前取数轮次已变化。")
            if row.deadline <= utc_now():
                status, summary, changed = "failed", _TIMEOUT, False
            if changed:
                key = str(step_id)
                if row.acquisition:
                    identifiers = "，".join(
                        f"{name}={row.acquisition[name]}"
                        for name in (
                            "admitted_source_id",
                            "subscription_id",
                            "check_id",
                            "acquisition_task_id",
                        )
                        if row.acquisition.get(name)
                    )
                    row.turns = [
                        turn | {"summary": f"{turn['summary']} {identifiers}"}
                        if turn["step_id"] == str(row.step_id)
                        and turn["action"] in ("acquire", "admit")
                        else turn
                        for turn in row.turns
                    ]
                row.submissions = {
                    **row.submissions,
                    key: row.submissions[key].split(":")[-1],
                }
                row.step_id, row.state = step_id, "processing"
                row.acquisition, row.result, row.reason, row.usage = (
                    None,
                    None,
                    None,
                    None,
                )
            else:
                _complete_turn(row, status, summary, step_id)
        return row

    async def _followup(
        self,
        caller: Caller,
        row: CuratorTaskRecord,
        request: CuratorRequest,
        check: Check,
    ) -> tuple[CuratorTaskRecord, tuple[NeedPlan, ModelUsage | None] | None]:
        previous = DataNeed.model_validate(row.need)
        plan, usage = NeedPlan(), None
        changed = False
        status: TurnStatus = "failed"
        summary: str | None = None
        try:
            async with asyncio.timeout(
                max(0, (row.deadline - utc_now()).total_seconds())
            ):
                check()
                if request.requirements is not None:
                    plan = NeedPlan(updates=request.requirements)
                elif request.message and not _PROGRESS.fullmatch(request.message):
                    new_source = _new_source(row, request.message, previous)
                    try:
                        if self.plan is None:
                            raise ModelError("本机尚未配置 Curator 模型。")
                        async with self._capacity:
                            plan, usage = await self.plan(request.message, previous)
                    except ModelError:
                        # Explicit external use already supersedes the internal grant.
                        if (
                            merge_need(previous, DataNeed(), request.message).purpose
                            != "external"
                        ):
                            raise
                    if new_source:
                        changed = True
                        if (
                            not plan.updates.query
                            or plan.updates.query == previous.query
                        ):
                            plan.updates.query = new_source[:160]
                changed = (
                    changed
                    or merge_need(previous, plan.updates, request.message) != previous
                )
                if not changed:
                    task = await self._present(caller, row, check)
                    if task.acquisition:
                        status, summary = (
                            task.acquisition.phase,
                            task.acquisition.status_detail,
                        )
                    else:
                        status, summary = task.status, task.reason
                    summary = plan.question or summary
                check()
        except TimeoutError:
            status, changed, summary = "failed", False, _TIMEOUT
        except (ModelError, KnowledgeError, CuratorError) as exc:
            status, changed = "failed", False
            summary = str(exc) if isinstance(exc, ModelError) else exc.detail
        except Exception as exc:
            status, changed, summary = "failed", False, "本轮追问暂时失败，请稍后再试。"
            _LOG.error(
                "Curator followup %s failed (%s)", request.step_id, type(exc).__name__
            )
        row = await asyncio.to_thread(
            self._settle_followup,
            caller,
            row,
            request.step_id,
            status,
            summary,
            changed=changed,
        )
        return row, (plan, usage) if row.step_id == request.step_id else None

    async def submit(
        self, caller: Caller, request: CuratorRequest, check: Check
    ) -> CuratorTask:
        row, created = await asyncio.to_thread(self._begin, caller, request)
        planned = None
        if created and row.step_id != request.step_id:
            row, planned = await self._followup(caller, row, request, check)
            created = planned is not None
        if created:
            stop = Event()
            key = (row.id, row.step_id)
            job = asyncio.create_task(
                self._execute(caller, row, request, check, stop, planned)
            )
            self._running[key] = job, stop
            job.add_done_callback(lambda _: self._running.pop(key, None))
        return await self._present(caller, row, check)

    async def get(self, caller: Caller, task_id: UUID, check: Check) -> CuratorTask:
        return await self._present(
            caller, await asyncio.to_thread(self._read, caller, task_id), check
        )

    def _cancel(
        self, caller: Caller, task_id: UUID, step_id: UUID, check: Check
    ) -> CuratorTaskRecord:
        with self.sessions.begin() as session:
            row = self._find(session, caller, task_id, lock=True)
            check()
            if row.step_id != step_id:
                raise CuratorError(409, "当前取数轮次已变化。")
            if row.state == "processing" and row.deadline > utc_now():
                row.reason = "已停止本轮取数。"
                _complete_turn(row, "cancelled", row.reason)
                row.investigation = None
            elif row.state == "complete" and row.investigation:
                row.reason = (
                    "已停止本次 Curator 流程。已提交的 M4 作业仍按原有规则处理。"
                )
                if _pending_followup(row):
                    _complete_turn(
                        row, "cancelled", row.reason, UUID(row.turns[-1]["step_id"])
                    )
                if row.acquisition:
                    link = AcquisitionLink.model_validate(row.acquisition)
                    link.phase, link.cancelled_at = "cancelled", utc_now()
                    link.status_detail, link.blocked_reason = row.reason, None
                    row.acquisition = link.model_dump(mode="json", exclude_none=True)
            else:
                return row
            row.state = "cancelled"
            row.turns = [
                *row.turns,
                _turn(step_id, "cancel", "停止取数", "cancelled", row.reason),
            ]
        return row

    async def cancel(
        self,
        caller: Caller,
        task_id: UUID,
        step_id: UUID,
        check: Check,
    ) -> CuratorTask:
        row = await asyncio.to_thread(self._cancel, caller, task_id, step_id, check)
        if row.state == "cancelled" and (
            running := self._running.get((task_id, step_id))
        ):
            job, stop = running
            stop.set()
            job.cancel()
        return await self._present(caller, row, check)

    async def bundle(
        self,
        caller: Caller,
        task_id: UUID,
        step_id: UUID,
        check: Check,
        *,
        sha256: str | None = None,
    ) -> CuratorResult:
        row = await asyncio.to_thread(self._read, caller, task_id)
        if row.step_id == step_id:
            task = await self._present(caller, row, check)
            if task.evidence_url and task.result:
                if row.acquisition and row.acquisition.get("check_id"):
                    if (
                        sha256
                        == hashlib.sha256(evidence_bytes(task.result)).hexdigest()
                    ):
                        return task.result
                else:
                    return task.result
        raise CuratorError(409, "该轮固定证据当前不可交付。")

    async def close(self) -> None:
        jobs = list(self._running.values())
        for job, stop in jobs:
            stop.set()
            job.cancel()
        await asyncio.gather(*(job for job, _ in jobs), return_exceptions=True)
