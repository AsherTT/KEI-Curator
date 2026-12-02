"""Compare bounded, metadata-only candidates for a Curator coverage gap."""

import hashlib
import json
import re
from collections.abc import Callable
from time import monotonic
from typing import Literal
from urllib.parse import urlsplit
from uuid import UUID

from sqlalchemy import or_, select
from sqlalchemy.orm import Session, sessionmaker

from kei.acquisition import huggingface, official, roboflow
from kei.adapters.database import Source, Subscription
from kei.contracts.curator import DataNeed, InvestigationCandidate, InvestigationResult
from kei.contracts.subscriptions import (
    HuggingFaceTarget,
    OfficialTarget,
    RoboflowTarget,
)

_HF_LINK = re.compile(
    r"https://huggingface\.co/datasets/([\w.-]+/[\w.-]+)"
    r"(?:/(?:blob|resolve)/([\w.-]+)/([\w./-]+))?",
    re.A | re.I,
)
_RF_LINK = re.compile(
    r"https://universe\.roboflow\.com/([\w-]+)/([\w-]+)"
    r"(?:/dataset/([1-9][0-9]{0,8}))?",
    re.A | re.I,
)
_REPO = re.compile(r"(?<![\w/])([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)(?![\w/])")
_LICENSE_ALIASES = {
    "open-government-licence-v3.0": "ogl-uk-3.0",
    "open-government-licence-3.0": "ogl-uk-3.0",
    "ogl-v3.0": "ogl-uk-3.0",
    "ogl-3.0": "ogl-uk-3.0",
    "cc0": "cc0-1.0",
    "creative-commons-zero-v1.0-universal": "cc0-1.0",
    "creative-commons-attribution-4.0-international": "cc-by-4.0",
    "creative-commons-attribution-sharealike-4.0-international": "cc-by-sa-4.0",
    "mit-license": "mit",
    "apache-license-2.0": "apache-2.0",
    "isc-license": "isc",
    "the-unlicense": "unlicense",
    "公有领域": "public-domain",
}
_INTERNAL_LICENSE = "内部授权-仅限内部分析"
_VERIFIED = {
    "ogl-uk-3.0",
    "cc0-1.0",
    "cc-by-4.0",
    "cc-by-sa-4.0",
    "mit",
    "apache-2.0",
    "bsd-2-clause",
    "bsd-3-clause",
    "isc",
    "unlicense",
    "public-domain",
    _INTERNAL_LICENSE,
}
_NO_LICENSE_EVIDENCE = "缺少已核实且适用于内部用途的许可，请核对来源后重新调查。"
_RESTRICTED = {
    "all-rights-reserved",
    "proprietary",
    "no-license",
    "unlicensed",
    "no-permission",
    "保留所有权利",
    "无授权",
    "禁止使用",
}
_TOPIC_WORDS = {
    "for",
    "and",
    "the",
    "data",
    "dataset",
    "table",
    "image",
    "hugging",
    "face",
    "huggingface",
    "https",
    "roboflow",
    "universe",
    "blob",
    "resolve",
}
_MAX_CANDIDATES = 6


def digest(value: object) -> str:
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


def license_key(value: str | None) -> str:
    normalized = re.sub(r"[\s_-]+", "-", (value or "").strip().casefold()).rstrip(".")
    return _LICENSE_ALIASES.get(normalized, normalized)


def license_status(value: str | None) -> Literal["verified", "unverified", "blocked"]:
    normalized = license_key(value)
    if normalized in _RESTRICTED:
        return "blocked"
    return "verified" if normalized in _VERIFIED else "unverified"


def actionable(candidate: InvestigationCandidate) -> bool:
    return bool(
        candidate.target
        and candidate.license_status == "verified"
        and license_status(candidate.license_name) == "verified"
        and not candidate.blocking_reasons
    )


def read_investigation(data: dict[str, object] | None) -> InvestigationResult | None:
    if not data:
        return None
    result = InvestigationResult.model_validate(data)
    for candidate in result.candidates:
        status = license_status(candidate.license_name)
        if (
            license_key(candidate.license_name) == _INTERNAL_LICENSE
            and candidate.registered_source_id is None
        ):
            status = "unverified"
        if candidate.license_status == "verified" and status != "verified":
            candidate.license_status = status
        if candidate.license_status != "verified":
            candidate.recommended = False
            if not candidate.blocking_reasons:
                candidate.blocking_reasons.append(_NO_LICENSE_EVIDENCE)
    if not any(map(actionable, result.candidates)):
        result.summary = "找到相关线索，当前缺少可准入的固定目标或许可。"
    return result


def _topics(query: str) -> list[str]:
    return list(
        dict.fromkeys(
            word
            for word in re.findall(r"[^\W_]{2,}", query.casefold())
            if word not in _TOPIC_WORDS and not word.isdigit()
        )
    )[:6]


def _origin(value: str | None) -> str | None:
    if not value:
        return None
    try:
        url = urlsplit(value)
        if (
            url.scheme in ("http", "https")
            and url.hostname
            and url.username is None
            and url.password is None
            and not (url.query or url.fragment)
        ):
            return value
    except ValueError:
        pass
    return None


def _scope_gaps(need: DataNeed) -> list[str]:
    gaps = []
    if need.month:
        gaps.append(f"元数据无法确认 {need.month} 的完整覆盖。")
    if need.columns or need.filters:
        gaps.append("字段及筛选覆盖需要在固定样本质检时核对。")
    return gaps


def _license_conflict(upstream: str | None, recorded: str | None) -> str | None:
    if "blocked" in (license_status(upstream), license_status(recorded)):
        return "来源许可明确限制使用，当前无法准入。"
    upstream_key, recorded_key = license_key(upstream), license_key(recorded)
    if upstream_key and recorded_key and upstream_key != recorded_key:
        return "上游声明与目录许可不一致，需要先核对。"
    return None


def directory_conflict(
    session: Session, candidate: InvestigationCandidate
) -> str | None:
    # M4 Hub subscriptions use a shared host. The directory can separately name
    # the dataset URL, including when an older proposal did not bind that row.
    if not candidate.origin_url or not candidate.target:
        return None
    origin = candidate.origin_url.rstrip("/")
    names = session.scalars(
        select(Source.license_name).where(Source.origin_url.in_((origin, origin + "/")))
    )
    for name in names:
        if reason := _license_conflict(candidate.license_name, name):
            return reason
    return None


def license_fields(
    upstream: str | None, source: Source | None, blockers: list[str]
) -> tuple[str | None, Literal["verified", "unverified", "blocked"]]:
    recorded = source.license_name if source else None
    status = license_status(upstream)
    if reason := _license_conflict(upstream, recorded):
        blockers.append(reason)
        return upstream or recorded, "blocked"
    if license_key(upstream) == _INTERNAL_LICENSE and not (
        source
        and source.approved_for_use
        and license_key(recorded) == _INTERNAL_LICENSE
    ):
        status = "unverified"
    if status == "unverified":
        blockers.append(_NO_LICENSE_EVIDENCE)
    return upstream or recorded, status


def _hf_file(need: DataNeed, path: str) -> bool:
    suffixes = (".csv", ".xlsx") if need.kind == "table" else (".txt", ".pdf")
    return need.kind in ("table", "document") and path.casefold().endswith(suffixes)


class CuratorInvestigation:
    def __init__(
        self,
        sessions: sessionmaker[Session],
        *,
        hf_proxy: str | None = None,
        roboflow_key: str | None = None,
    ) -> None:
        self.sessions = sessions
        self.hf_proxy = hf_proxy
        self.roboflow_key = roboflow_key

    def _registered(
        self, need: DataNeed, hints: str, origins: set[str]
    ) -> tuple[list[Source], list[tuple[Source, HuggingFaceTarget]]]:
        terms = _topics(need.query)
        predicates = [Source.name.icontains(term, autoescape=True) for term in terms]
        if origins:
            predicates.append(Source.origin_url.in_(origins))
        if _HF_LINK.search(hints) or re.search(r"hugging\s*face|\bhf\b", hints, re.I):
            predicates.append(
                Source.origin_url.in_((huggingface.ORIGIN, huggingface.ORIGIN + "/"))
            )
        if not predicates:
            return [], []
        with self.sessions() as session:
            sources = list(
                session.scalars(
                    select(Source)
                    .where(or_(*predicates))
                    .order_by(Source.created_at, Source.id)
                    .limit(24)
                )
            )
            hf_bindings: list[tuple[Source, HuggingFaceTarget]] = []
            by_id = {source.id: source for source in sources}
            subscriptions = session.scalars(
                select(Subscription)
                .where(
                    Subscription.source_id.in_(by_id),
                    Subscription.target["kind"].astext == "huggingface",
                )
                .order_by(Subscription.created_at, Subscription.id)
                .limit(12)
            )
            for subscription in subscriptions:
                parsed = HuggingFaceTarget.model_validate(subscription.target)
                if _hf_file(need, parsed.path):
                    hf_bindings.append((by_id[subscription.source_id], parsed))
        return sources, hf_bindings

    def _huggingface(
        self,
        need: DataNeed,
        repo_id: str,
        revision: str,
        path: str | None,
        source: Source | None,
        deadline: float,
    ) -> InvestigationCandidate:
        origin = f"{huggingface.ORIGIN}/datasets/{repo_id}"
        target = None
        upstream_license = None
        blockers: list[str] = []
        gaps = _scope_gaps(need)
        size = None
        modified = None
        try:
            repo = huggingface.resolve_commit(
                repo_id, revision, proxy=self.hf_proxy, deadline=deadline
            )
            upstream_license = repo.license
            modified = repo.last_modified
            if path is None:
                files = [
                    name for name in dict.fromkeys(repo.files) if _hf_file(need, name)
                ]
                if len(files) == 1:
                    path = files[0]
            if path is None:
                blockers.append("请指定可交付的单文件路径。")
            elif not _hf_file(need, path):
                blockers.append("该文件表示没有符合本需求类型的 M5 交付路径。")
            else:
                size = huggingface.check_file(
                    repo_id,
                    path,
                    repo.commit_sha,
                    proxy=self.hf_proxy,
                    deadline=deadline,
                )
                target = HuggingFaceTarget(
                    kind="huggingface",
                    repo_id=repo_id,
                    path=path,
                    revision=repo.commit_sha,
                )
        except huggingface.HuggingFaceError as exc:
            blockers.append(f"无法核实公开仓库或固定文件元数据（{exc.code}）。")
        license_name, status = license_fields(upstream_license, source, blockers)
        if need.published_since and (
            not modified or modified.date() < need.published_since
        ):
            gaps.append("目前的仓库更新记录无法满足所需时效。")
        return InvestigationCandidate(
            candidate_id=digest(
                ["huggingface", repo_id, target.revision if target else revision, path]
            ),
            title=repo_id + (f" / {path}" if path else ""),
            publisher=repo_id.split("/")[0],
            connector_kind="huggingface",
            origin_url=origin,
            target=target,
            registered_source_id=source.id if source else None,
            coverage=f"公开仓库的单文件快照，{path or '文件范围待确认'}。",
            license_name=license_name,
            license_status=status,
            freshness=f"仓库更新于 {modified.date()}"
            if modified
            else "仓库更新时间未核实。",
            quality_risks=["许可来自上游仓库声明。具体字段、内容和质量需另行复核。"],
            cost=f"只获取单文件，元数据标示 {size} 字节。"
            if size
            else "单文件上限 1 MiB。",
            gaps=gaps,
            blocking_reasons=blockers,
        )

    def _roboflow(
        self,
        need: DataNeed,
        target: RoboflowTarget,
        version: str | None,
        source: Source | None,
        key: str,
        deadline: float,
    ) -> InvestigationCandidate:
        identity = f"{target.workspace}/{target.project}"
        blockers: list[str] = []
        gaps = _scope_gaps(need)
        upstream_license = None
        selected = None
        try:
            result, upstream_license = roboflow.inspect_project(
                target, key, deadline=deadline
            )
            selected = next(
                (
                    item
                    for item in reversed(result.versions)
                    if version is None or item.revision == f"rf-version-{version}"
                ),
                None,
            )
            if selected is None:
                blockers.append("该项目没有找到请求的固定版本。")
        except roboflow.RoboflowError as exc:
            blockers.append(f"无法核实项目及版本元数据（{exc.code}）。")
        license_name, status = license_fields(upstream_license, source, blockers)
        modified = selected.upstream_updated_at if selected else None
        if need.published_since and (
            not modified or modified.date() < need.published_since
        ):
            gaps.append("目前的项目版本记录无法满足所需时效。")
        if need.category or need.split:
            gaps.append("类别及划分需以交付时的固定标注成员为准。")
        return InvestigationCandidate(
            candidate_id=digest(["roboflow", identity, version, target.format]),
            title=identity,
            publisher=target.workspace,
            connector_kind="roboflow",
            origin_url=f"https://universe.roboflow.com/{identity}",
            target=target,
            registered_source_id=source.id if source else None,
            coverage="目标检测标注集，"
            + (selected.revision if selected else "版本待确认")
            + "。",
            license_name=license_name,
            license_status=status,
            freshness=f"版本创建于 {modified.date()}"
            if modified
            else "版本时间未核实。",
            quality_risks=["上游加工快照，可能已经预处理、增强或重划分。"],
            cost="元数据只读查询。获取受导出配额、时间和包大小限制。",
            gaps=gaps,
            blocking_reasons=blockers,
            upstream_revision=selected.revision if selected else None,
        )

    def investigate(
        self,
        need: DataNeed,
        hints: str,
        checkpoint: Callable[[], None],
        *,
        step_id: UUID,
    ) -> InvestigationResult | None:
        if need.purpose == "external" or not need.query:
            return None
        topic = re.sub(r"\s+", "", f"{need.query} {hints}").casefold()
        official_matches = [
            (resource, info)
            for resource in official.RESOURCES.values()
            if (info := resource.investigation)
            and any(
                re.sub(r"\s+", "", key).casefold() in topic for key in info.keywords
            )
        ]
        hf_links = [match.groups() for match in _HF_LINK.finditer(hints)][:3]
        rf_links = [match.groups() for match in _RF_LINK.finditer(hints)][:3]
        origins = {resource.origin_url for resource, _ in official_matches}
        origins.update(f"https://universe.roboflow.com/{w}/{p}" for w, p, _ in rf_links)
        origins.update(origin + "/" for origin in tuple(origins))
        sources, bindings = self._registered(need, hints, origins)
        by_origin = {source.origin_url: source for source in reversed(sources)}
        candidates = []
        for resource, info in official_matches:
            source = by_origin.get(resource.origin_url)
            blockers = []
            gaps = _scope_gaps(need)
            if need.published_since and info.published_on < need.published_since:
                gaps.append("该官方汇编早于所需时效。")
            if need.kind != {"text": "document", "table": "table"}[resource.asset_kind]:
                blockers.append("该资源的表示与所需数据类型不同。")
            if resource.filename.endswith(".json"):
                blockers.append("该 JSON 摘要目前没有 M5 文档交付路径。")
            license_name, status = license_fields(info.license_name, source, blockers)
            candidates.append(
                InvestigationCandidate(
                    candidate_id=resource.key,
                    title=info.title,
                    publisher=info.publisher,
                    connector_kind="official_http",
                    origin_url=resource.origin_url,
                    target=OfficialTarget(kind="official_http", resource=resource.key),
                    registered_source_id=source.id if source else None,
                    coverage=info.coverage,
                    license_name=license_name,
                    license_status=status,
                    freshness=f"上游发布 {info.published_on.isoformat()}，年度统计。",
                    quality_risks=list(info.quality_risks),
                    cost=info.cost,
                    gaps=gaps,
                    blocking_reasons=blockers,
                )
            )
        hf_selected: dict[tuple[str, str, str | None], Source | None] = {}
        for repo, revision, path in hf_links:
            hf_selected[(repo, revision or "main", path)] = None
        if not hf_links and re.search(r"hugging\s*face|\bhf\b", hints, re.I):
            if match := _REPO.search(hints):
                hf_selected[(match[1], "main", None)] = None
        rf_selected = {(w, p, v): None for w, p, v in rf_links}
        for source, target in bindings:
            if not huggingface.origin_matches(source.origin_url):
                continue
            matches = [
                item
                for item in hf_selected
                if item[0] == target.repo_id and item[2] in (None, target.path)
            ]
            for identity in matches:
                if hf_selected[identity] is None:
                    hf_selected[identity] = source
            if (not hf_links and not matches) or any(
                item[2] is None for item in matches
            ):
                hf_selected.setdefault(
                    (target.repo_id, target.revision, target.path), source
                )
        for source in sources:
            origin = _origin(source.origin_url)
            if huggingface.origin_matches(origin) and (
                repo_match := _REPO.search(source.name)
            ):
                repo_id = repo_match[1]
                bound = [identity for identity in hf_selected if identity[0] == repo_id]
                for identity in bound or [(repo_id, "main", None)]:
                    if hf_selected.get(identity) is None:
                        hf_selected[identity] = source
            elif origin and (hf_match := _HF_LINK.fullmatch(origin.rstrip("/"))):
                repo, revision, path = hf_match.groups()
                hf_selected.setdefault((repo, revision or "main", path), None)
            elif origin and (rf_match := _RF_LINK.fullmatch(origin.rstrip("/"))):
                w, p, v = rf_match.groups()
                rf_selected.setdefault((w, p, v), None)
        deadline = monotonic() + 12
        for (repo, revision, path), source in list(hf_selected.items())[:3]:
            checkpoint()
            candidates.append(
                self._huggingface(need, repo, revision, path, source, deadline)
            )
        if need.kind == "dataset" and self.roboflow_key:
            for w, p, v in list(rf_selected)[:3]:
                checkpoint()
                origin = f"https://universe.roboflow.com/{w}/{p}"
                source = by_origin.get(origin) or by_origin.get(origin + "/")
                try:
                    rf_target = RoboflowTarget(kind="roboflow", workspace=w, project=p)
                except ValueError:
                    continue
                candidates.append(
                    self._roboflow(
                        need, rf_target, v, source, self.roboflow_key, deadline
                    )
                )
            if not any(
                candidate.connector_kind == "roboflow" for candidate in candidates
            ):
                candidates.append(
                    InvestigationCandidate(
                        candidate_id="roboflow-project-needed",
                        title="Roboflow Universe",
                        publisher="Roboflow Universe",
                        connector_kind="roboflow",
                        origin_url="https://universe.roboflow.com/",
                        coverage="目标检测图像与标注。",
                        license_status="unverified",
                        freshness="需指定项目和版本。",
                        quality_risks=["上游加工快照，可能已有预处理及增强。"],
                        cost="受提供方导出配额及包大小限制。",
                        blocking_reasons=["请提供匹配的 Roboflow Universe 项目地址。"],
                    )
                )
        terms = _topics(need.query)
        used = {candidate.registered_source_id for candidate in candidates}
        for source in sources:
            if source.id in used or not any(
                term in source.name.casefold() for term in terms
            ):
                continue
            blockers = ["暂无匹配的受控目标，需补充受支持的项目或文件信息。"]
            license_name, status = license_fields(
                source.license_name if source.approved_for_use else None,
                source,
                blockers,
            )
            candidates.append(
                InvestigationCandidate(
                    candidate_id=digest(["registered", str(source.id)]),
                    title=source.name,
                    publisher=source.name,
                    connector_kind="registered",
                    origin_url=_origin(source.origin_url),
                    registered_source_id=source.id,
                    coverage="目录中已登记，目标覆盖待核实。",
                    license_name=license_name,
                    license_status=status,
                    freshness="目录没有固定上游版本信息。",
                    quality_risks=["缺少可验证的文件及覆盖信息。"],
                    cost="获取成本未核实。",
                    gaps=_scope_gaps(need),
                    blocking_reasons=blockers,
                )
            )
        if not candidates:
            return None
        unique: dict[str, InvestigationCandidate] = {}
        for candidate in candidates:
            previous = unique.get(candidate.candidate_id)
            if previous is None or (
                candidate.registered_source_id and not previous.registered_source_id
            ):
                unique[candidate.candidate_id] = candidate
        with self.sessions() as session:
            for item in unique.values():
                if item.license_status != "blocked" and (
                    reason := directory_conflict(session, item)
                ):
                    item.license_status = "blocked"
                    item.blocking_reasons.append(reason)
        ranked = sorted(
            unique.values(),
            key=lambda item: (
                not actionable(item),
                len(item.gaps),
                item.license_status != "verified",
                item.connector_kind != "official_http",
                item.candidate_id,
            ),
        )[:_MAX_CANDIDATES]
        ranked[0].recommended = actionable(ranked[0])
        summary = (
            "已找到可供人工确认的受控来源。请先核对候选的覆盖和许可。"
            if ranked[0].recommended
            else "找到相关线索，当前缺少可准入的固定目标或许可。"
        )
        return InvestigationResult(
            proposal_sha256=digest(
                {
                    "step_id": str(step_id),
                    "need": need.model_dump(mode="json"),
                    "candidates": [item.model_dump(mode="json") for item in ranked],
                }
            ),
            candidates=ranked,
            summary=summary,
        )
