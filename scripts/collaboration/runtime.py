"""KEI collaboration state, evidence gates and a reproducible context entrypoint.

Run with the existing backend Python (Pydantic). No product imports or database I/O.
Local evidence records require human provenance review; this is not an identity service.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import os
import re
import subprocess
import sys
import uuid
from contextlib import contextmanager
from pathlib import Path
from typing import Annotated, Literal

from pydantic import BaseModel, ConfigDict, Field, ValidationError

STATE = "docs/collaboration/state.json"
PAGE = "docs/collaboration/current-state.md"
SCHEMA = "docs/collaboration/state.schema.json"
EVIDENCE_STORAGE = Path("E:/Codex存储")
RELOCATED_AUDITS = Path("E:/通用Agent工作区/evidence/KEICurator-audits")
ARCHIVED_IMPLEMENTATIONS = {
    "M6.1/candidate-01": (
        "6ea475cf46adbc31fb9711c4f7c8e9cfca8f6990e66068a7d869db0096854533",
        ".tmp/m6-1-20261130/candidate-01/files",
    ),
    "H2/candidate-02": (
        "66725b2654fb32329e2e4017cdd23d30dc0ecf4b45d636e2402d6f682e2a8a58",
        ".tmp/project-hardening-h2/candidate-02-r2/source",
    ),
}
Digest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
GitSha = Annotated[str, Field(pattern=r"^[0-9a-f]{40}$")]
Text = Annotated[str, Field(min_length=1, max_length=600)]
Result = Literal["not run", "blocked", "failed", "passed"]


class Record(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Ref(Record):
    path: Text
    sha256: Digest


class Actor(Record):
    model_family: Literal["gpt", "glm", "deepseek"]
    session_id: Text
    identity: Literal["unverified", "human_reviewed"] = "unverified"
    identity_evidence: Ref | None = None


class TestRun(Record):
    status: Result = "not run"
    actor: Text | None = None
    receipt: Ref | None = None
    reason: Text | None = None


class Review(Record):
    status: Result = "not run"
    actor: Text | None = None
    receipt: Ref | None = None


class Task(Record):
    stage: Text
    title: Text
    state: Literal["in_progress", "awaiting_glm", "awaiting_review", "accepted"]
    spec: Ref
    handoff: Text
    candidate_id: Text
    base: GitSha
    head: GitSha
    implementation: Ref | None
    developers: Annotated[list[Text], Field(min_length=1)]
    required_checks: Annotated[list[Text], Field(min_length=1)]
    test: TestRun = Field(default_factory=TestRun)
    review: Review = Field(default_factory=Review)
    tester_family: Literal["glm", "deepseek"] = "glm"
    replacement_authorization: Ref | None = None
    next_action: Text
    notes: list[Text] = Field(default_factory=list)


class Milestone(Record):
    stage: Text
    decision: Literal["accepted_by_user_substitution"]
    evidence: Ref


class State(Record):
    schema_version: Literal[1]
    state_revision: Annotated[int, Field(ge=1)]
    branch: Text
    head: GitSha
    actors: dict[Text, Actor]
    tasks: Annotated[list[Task], Field(min_length=1)]
    milestones: list[Milestone] = Field(default_factory=list)


class GateError(ValueError):
    pass


def digest(path: Path) -> str:
    with path.open("rb") as handle:
        result = hashlib.file_digest(handle, "sha256")
    return result.hexdigest()


def json_read(path: Path):
    return json.loads(path.read_text(encoding="utf-8-sig"))


def local(root: Path, name: str) -> Path:
    if (
        "\\" in name
        or Path(name).is_absolute()
        or ".." in Path(name).parts
        or ":" in name
    ):
        raise GateError("仓库相对路径非法")
    path = (root / name).resolve()
    if not path.is_relative_to(root) or path == root:
        raise GateError("路径越过工作区")
    return path


def referenced(root: Path, ref: Ref) -> Path:
    path = Path(ref.path)
    if path.is_absolute():
        supplied_drive = path.drive.removeprefix("\\\\?\\").casefold()
        path = path.resolve()
        allowed = path.is_relative_to(root.parent)
        if os.name == "nt":
            allowed = supplied_drive == path.drive.casefold() == "e:" and (
                allowed or path.is_relative_to(EVIDENCE_STORAGE)
                or path.is_relative_to(RELOCATED_AUDITS)
            )
        if not allowed:
            raise GateError("外部证据须位于 E 盘项目同级目录或 E:/Codex存储")
    else:
        path = local(root, ref.path)
    if not path.is_file() or digest(path) != ref.sha256:
        raise GateError(f"引用缺失或摘要不符：{ref.path}")
    return path


def archived_source(task: Task) -> str | None:
    entry = ARCHIVED_IMPLEMENTATIONS.get(task.candidate_id)
    if (
        entry
        and task.state == "accepted"
        and task.implementation
        and task.implementation.sha256 == entry[0]
    ):
        return entry[1]
    return None


def manifest_check(root: Path, ref: Ref, snapshot: str | None = None):
    value = json_read(referenced(root, ref))
    members = value.get("files") if isinstance(value, dict) else None
    if not isinstance(members, list) or not members:
        raise GateError("实现清单需要非空 files")
    source = local(root, snapshot) if snapshot else root
    if not source.is_dir():
        raise GateError(f"固定候选快照缺失：{snapshot}")
    seen = set()
    for member in members:
        if not isinstance(member, dict) or set(member) - {"path", "sha256", "bytes"}:
            raise GateError("实现成员格式非法")
        name, expected = member.get("path"), member.get("sha256")
        if not isinstance(name, str) or name.casefold() in seen:
            raise GateError("重复或非法实现路径")
        seen.add(name.casefold())
        path = local(source, name)
        if expected is None:
            if path.exists():
                raise GateError(f"预期删除的实现仍存在：{name}")
        elif (
            not re.fullmatch(r"[0-9a-f]{64}", str(expected))
            or not path.is_file()
            or digest(path) != expected
        ):
            raise GateError(f"实现漂移：{name}")


def identity_check(root: Path, state: State, actor_id: str):
    actor = state.actors[actor_id]
    if actor.identity != "human_reviewed" or actor.identity_evidence is None:
        raise GateError("执行者身份尚未由人工核实；角色字符串不构成身份凭证")
    proof = json_read(referenced(root, actor.identity_evidence))
    if not isinstance(proof, dict):
        raise GateError("身份核实记录必须是对象")
    if any(
        proof.get(key) != value
        for key, value in {
            "actor": actor_id,
            "session_id": actor.session_id,
            "model_family": actor.model_family,
        }.items()
    ) or proof.get("source") not in {"host_record", "user_confirmation"}:
        raise GateError("身份核实记录与执行者不符")
    # The referenced host/user evidence is reviewed by a person, not authenticated here.
    referenced(root, Ref.model_validate(proof.get("evidence")))


def receipt_check(root: Path, state: State, task: Task, review=False):
    record = task.review if review else task.test
    if not record.actor or record.actor not in state.actors or not record.receipt:
        raise GateError("缺少执行者或实际执行记录")
    identity_check(root, state, record.actor)
    receipt = json_read(referenced(root, record.receipt))
    if not isinstance(receipt, dict):
        raise GateError("执行记录必须是对象")
    if (
        not task.implementation
        or receipt.get("candidate_sha256") != task.implementation.sha256
    ):
        raise GateError("报告对应的候选身份不符")
    actor = state.actors[record.actor]
    if (
        receipt.get("actor") != record.actor
        or receipt.get("session_id") != actor.session_id
    ):
        raise GateError("执行记录与模型会话不符")
    evidence = receipt.get("evidence")
    if not isinstance(evidence, list) or not evidence:
        raise GateError("执行记录缺少原始证据")
    for item in evidence:
        referenced(root, Ref.model_validate(item))
    if review:
        if actor.model_family != "gpt" or receipt.get("verdict") != "passed":
            raise GateError("缺少 GPT 最终技术复核通过记录")
        if (
            not task.test.receipt
            or receipt.get("test_receipt_sha256") != task.test.receipt.sha256
        ):
            raise GateError("技术复核未绑定本次测试记录")
    else:
        developers = [state.actors[key] for key in task.developers]
        if record.actor in task.developers or any(
            dev.model_family == actor.model_family or dev.session_id == actor.session_id
            for dev in developers
        ):
            raise GateError("开发者或同模型子代理不能占独立验收栏")
        if actor.model_family != task.tester_family:
            raise GateError("验收角色与指定角色不符")
        if task.tester_family != "glm":
            if task.replacement_authorization is None:
                raise GateError("替代 GLM 需要用户明确指定的证据")
            authorization = json_read(referenced(root, task.replacement_authorization))
            if not isinstance(authorization, dict) or any(
                authorization.get(key) != value
                for key, value in {
                    "decision": "replace_glm",
                    "stage": task.stage,
                    "model_family": task.tester_family,
                }.items()
            ):
                raise GateError("替代验收授权未指向本阶段与实际角色")
            referenced(root, Ref.model_validate(authorization.get("evidence")))
        checks = receipt.get("checks")
        if not isinstance(checks, dict) or any(
            type(checks.get(key)) is not int or checks[key] != 0
            for key in task.required_checks
        ):
            raise GateError("必测链路缺失、未执行或失败")


def validate(root: Path, state: State):
    stages = [task.stage for task in state.tasks]
    if len(stages) != len(set(stages)):
        raise GateError("阶段重复")
    for milestone in state.milestones:
        referenced(root, milestone.evidence)
    for task in state.tasks:
        if task.head != state.head:
            raise GateError("任务与状态 HEAD 不一致")
        if len(task.required_checks) != len(set(task.required_checks)):
            raise GateError("必测项目重复")
        if len(task.developers) != len(set(task.developers)):
            raise GateError("开发者重复")
        if any(key not in state.actors for key in task.developers):
            raise GateError("开发者身份未知")
        referenced(root, task.spec)
        if not local(root, task.handoff).is_file():
            raise GateError("交接入口不存在")
        if task.state != "in_progress" and task.implementation is None:
            raise GateError("待验收或通过状态须固定实现清单")
        if task.implementation:
            manifest_check(root, task.implementation, archived_source(task))
        if task.test.status == "blocked" and (
            not task.test.reason or not task.test.receipt
        ):
            raise GateError("blocked 须有实际阻塞原因与证据")
        if task.test.status == "blocked":
            referenced(root, task.test.receipt)
        if task.test.status == "passed":
            receipt_check(root, state, task)
        if task.review.status == "passed":
            if task.test.status != "passed":
                raise GateError("最终技术复核不能先于独立实测通过")
            receipt_check(root, state, task, review=True)
        if (
            task.state in {"awaiting_review", "accepted"}
            and task.test.status != "passed"
        ):
            raise GateError("独立实测未通过，拒绝提升状态")
        if task.state == "accepted" and task.review.status != "passed":
            raise GateError("最终技术复核未通过，拒绝 accepted")


def load(root: Path) -> State:
    state = State.model_validate(json_read(root / STATE))
    validate(root, state)
    return state


def line(value: str) -> str:
    return value.replace("\n", " ").replace("\r", " ").replace("|", "\\|")


def page_link(path: str, label: str) -> str:
    target = os.path.relpath(path, "docs/collaboration").replace("\\", "/")
    return f"[{label}]({target})"


def render(state: State) -> str:
    out = [
        "# 当前交接状态",
        "",
        "<!-- generated: scripts/collaboration/runtime.py render; edit state.json -->",
        "",
        f"状态版本：{state.state_revision}。当前事实由 [state.json](state.json) 维护；本页为生成投影。",
        "",
        f"分支 `{state.branch}`，HEAD `{state.head}`。含既有未提交及未跟踪实现，按阶段清单确认范围。",
        "",
    ]
    for task in state.tasks:
        heading = "当前产品任务" if task.stage.startswith("M") else "并行维护任务"
        out += [
            f"## {heading}",
            "",
            f"**{task.stage}：{line(task.title)}**",
            "",
            "| 字段 | 当前事实 |",
            "|---|---|",
            f"| 状态 / 候选 | `{task.state}` / `{task.candidate_id}` |",
            f"| 开发参与者 | {', '.join(task.developers)} |",
            f"| 独立验收 | {task.tester_family.upper()}：`{task.test.status}`；执行者 {task.test.actor or '尚未执行'} |",
            f"| 独立验收报告复核 | `{task.review.status}`；执行者 {task.review.actor or '尚未执行'} |",
            f"| 下一合法动作 | {line(task.next_action)} |",
            "",
            f"Spec：{page_link(task.spec.path, task.stage + ' Spec')}；固定交接：{page_link(task.handoff, '领取任务')}。",
            "",
        ]
        if task.implementation:
            out += [
                f"实现清单：`{task.implementation.path}`，SHA-256 `{task.implementation.sha256}`。",
                "",
            ]
        if snapshot := archived_source(task):
            out += [f"历史实现核对目录为 `{snapshot}`。", ""]
        for note in task.notes:
            out += [f"- {line(note)}"]
        out.append("")
    out += ["## 已验收节点与后续范围", ""]
    for milestone in state.milestones:
        out += [
            f"- {milestone.stage}：本次用户指定替代验收；依据 `{milestone.evidence.path}`，不改写成 GLM 实测。"
        ]
    out += [
        "",
        "M1、M2、M3、M4.1、M4.2a 的既有验收与证据见[阶段索引](../development/stages/README.md)。",
        "Roboflow 仅有准备与 Spec 草案，未开发；Dagster、生产订阅 UI、知识服务、Curator 和部署尚未接入。",
        "",
        "## 下个会话入口",
        "",
        "先运行 `scripts/collaboration.ps1 context`，按上方对应任务领取下一合法动作。",
        "角色规则见[角色与交接](roles-and-workflow.md)，命令及恢复方法见[状态操作说明](state-workflow.md)。",
        "测试按产品固定交接使用经核实的 55433/kei_curator_test，保留 55432；不直接执行 backend.ps1 check。",
        "主工作区与 demo 实验工作树隔离；全部产物在 E 盘。验收通过不自动授权提交、推送、合并或部署。",
        "历史状态、角色切换与服务经验见[H1 前像](../archive/project-hardening-2026-11-17/current-state-before-h1.md)。",
        "",
    ]
    return "\n".join(out)


def hooks_status(root: Path) -> str:
    if (root / ".codex/hooks.json").is_file():
        return "项目 hooks 配置存在，生效由宿主审核。"
    return "项目 hooks 已停用，通过 context 或 Orca 派单接手。"


def context(root: Path, state: State, limit: int) -> str:
    out = [
        f"KEI 接手上下文 revision={state.state_revision}；{state.branch}；HEAD={state.head}",
        "当前事实：docs/collaboration/state.json；规则：docs/collaboration/roles-and-workflow.md。",
        hooks_status(root),
    ]
    for task in state.tasks:
        out += [
            (
                f"{task.stage} {task.state}，候选 {task.candidate_id}；开发 {','.join(task.developers)}；"
                f"独立测试 {task.tester_family}:{task.test.status}；复核 {task.review.status}。"
            ),
            f"下一步：{task.next_action}",
            f"读取 {task.spec.path} 与 {task.handoff}。",
        ]
        if task.implementation:
            out.append(
                f"实现范围 {task.implementation.path}，SHA-256={task.implementation.sha256}。"
            )
        if snapshot := archived_source(task):
            out.append(f"历史实现核对目录 {snapshot}。")
    out += [
        "同模型子代理不替代 GLM；未执行记 not run，确认阻塞才记 blocked。",
        "所有产物 E 盘，保留 55432 与 demo；验收不授权 commit/push。",
    ]
    result = "\n".join(out)
    if len(result) > limit:
        raise GateError("上下文超过长度预算，须缩短状态字段，不能截掉门禁")
    return result


def atomic(path: Path, data: bytes):
    temporary = path.with_name(path.name + "." + uuid.uuid4().hex + ".tmp")
    try:
        with temporary.open("xb") as handle:
            handle.write(data)
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        temporary.unlink(missing_ok=True)


@contextmanager
def lock(root: Path):
    folder = root / ".tmp/collaboration"
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "state.lock"
    with path.open("x", encoding="utf-8") as handle:
        handle.write(str(os.getpid()))
    try:
        yield
    finally:
        path.unlink(missing_ok=True)


def update(root: Path, proposal: State, expected_revision: int):
    with lock(root):
        old = State.model_validate(json_read(root / STATE))
        if (
            old.state_revision != expected_revision
            or proposal.state_revision != expected_revision + 1
        ):
            raise GateError("state_revision 冲突；重新读取当前状态")
        before = {task.stage: task for task in old.tasks}
        if (
            proposal.head != old.head
            or proposal.branch != old.branch
            or proposal.milestones != old.milestones
        ):
            raise GateError("当前转换不能改写 Git 基线或历史验收决定")
        for task in proposal.tasks:
            if task.stage in before and not set(before[task.stage].developers).issubset(
                task.developers
            ):
                raise GateError("开发历史只能追加，不能删除参与者")
            if (
                task.stage in before
                and task.required_checks != before[task.stage].required_checks
            ):
                raise GateError("不能在状态推进时删改必测矩阵")
            if task.stage in before and task.spec != before[task.stage].spec:
                raise GateError("Spec 变化须先固定新的任务基线")
            previous = before.get(task.stage)
            if (
                previous
                and previous.implementation
                and task.implementation != previous.implementation
                and (
                    task.state != "in_progress"
                    or task.candidate_id == previous.candidate_id
                    or task.test.status != "not run"
                    or task.review.status != "not run"
                )
            ):
                raise GateError(
                    "更换候选须回到开发态、使用新候选名并清空旧测试/复核状态"
                )
        if set(before) != {task.stage for task in proposal.tasks}:
            raise GateError("本步不提供删除或新增任务的状态转换")
        for key, actor in old.actors.items():
            if key not in proposal.actors or any(
                getattr(proposal.actors[key], attr) != getattr(actor, attr)
                for attr in ("model_family", "session_id")
            ):
                raise GateError("已有执行者的模型与会话身份不可重写")
        validate(root, proposal)
        payload = (
            json.dumps(proposal.model_dump(), ensure_ascii=False, indent=2) + "\n"
        ).encode()
        page = render(proposal).encode()
        atomic(root / STATE, payload)
        try:
            atomic(root / PAGE, page)
        except OSError as exc:
            raise GateError(
                "JSON 已更新，Markdown 投影未写入；执行 render --write 恢复，勿重放旧 revision"
            ) from exc


def git_identity(root: Path, state: State):
    for command, expected in (
        (["branch", "--show-current"], state.branch),
        (["rev-parse", "HEAD"], state.head),
    ):
        actual = subprocess.run(
            ["git", *command], cwd=root, check=True, capture_output=True, text=True
        ).stdout.strip()
        if actual != expected:
            raise GateError("实际 Git 身份与状态不一致")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--root", type=Path, default=Path(__file__).resolve().parents[2]
    )
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("schema")
    sub.add_parser("check")
    rendering = sub.add_parser("render")
    rendering.add_argument("--write", action="store_true")
    ctx = sub.add_parser("context")
    ctx.add_argument("--limit", type=int, default=4500)
    sub.add_parser("hook")
    updating = sub.add_parser("update")
    updating.add_argument("--proposal", type=Path, required=True)
    updating.add_argument("--expected-revision", type=int, required=True)
    args = parser.parse_args()
    root = args.root.resolve(strict=True)
    try:
        if args.command == "schema":
            print(json.dumps(State.model_json_schema(), ensure_ascii=False, indent=2))
            return
        if args.command == "update":
            proposal = State.model_validate(json_read(args.proposal))
            git_identity(root, proposal)
            update(root, proposal, args.expected_revision)
            print(f"updated revision={proposal.state_revision}; Git 操作未获授权")
            return
        state = load(root)
        git_identity(root, state)
        if args.command == "check":
            if json_read(root / SCHEMA) != State.model_json_schema():
                raise GateError("schema 与执行模型不一致")
            if (root / PAGE).read_text(encoding="utf-8") != render(state):
                raise GateError("current-state 投影漂移；执行 render --write 恢复")
            print(
                f"passed revision={state.state_revision}; 候选及投影一致；不授予 Git 权限"
            )
            print(hooks_status(root))
        elif args.command == "render":
            if args.write:
                with lock(root):
                    state = load(root)
                    atomic(root / PAGE, render(state).encode())
            else:
                print(render(state), end="")
        elif args.command == "context":
            print(context(root, state, args.limit))
        else:
            event = json.load(sys.stdin)
            if event.get("hook_event_name") != "SessionStart":
                raise GateError("此入口仅接收 SessionStart")
            print(
                json.dumps(
                    {
                        "hookSpecificOutput": {
                            "hookEventName": "SessionStart",
                            "additionalContext": context(root, state, 4500),
                        }
                    },
                    ensure_ascii=False,
                )
            )
    except (
        GateError,
        ValidationError,
        OSError,
        ValueError,
        subprocess.CalledProcessError,
    ) as exc:
        # Avoid echoing evidence bodies, credentials or Pydantic input values.
        message = (
            "状态格式非法；请核对 schema"
            if isinstance(exc, ValidationError)
            else str(exc)
        )
        print(f"collaboration: {message}", file=sys.stderr)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
