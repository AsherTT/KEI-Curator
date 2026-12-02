import hashlib
import json
import re
from contextlib import nullcontext
from datetime import UTC
from pathlib import Path
from typing import Literal, cast
from uuid import UUID

from sqlalchemy import Connection, Select, case, func, select
from sqlalchemy.orm import Session, aliased, sessionmaker

from kei.adapters.blobs import BlobStore
from kei.adapters.database import (
    Asset,
    AssetVersion,
    DerivedRelease,
    DocumentCitation,
    ProcessingAttempt,
    ProcessingRun,
    PublicationEvent,
    Source,
)
from kei.adapters.leases import require_lease
from kei.contracts.catalog import (
    AssetInput,
    AssetKind,
    AssetPage,
    AssetRead,
    AssetSummary,
    CatalogStatus,
    DerivedDeliverySummary,
    ImportMetadata,
    PublicationEventRead,
    QualityReport,
    SourceApproval,
    SourceInput,
    SourceRead,
    VersionRead,
    VersionStatus,
)
from kei.processing.quality import inspect_content


class CatalogError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        self.status = status
        self.detail = detail


class Catalog:
    def __init__(
        self, sessions: sessionmaker[Session], blobs: BlobStore, max_upload_bytes: int
    ) -> None:
        self.sessions = sessions
        self.blobs = blobs
        self.max_upload_bytes = max_upload_bytes

    def create_source(
        self, data: SourceInput, *, session: Session | None = None
    ) -> SourceRead:
        with (
            self.sessions.begin()
            if session is None
            else nullcontext(session) as session
        ):
            source = Source(
                name=data.name,
                origin_url=str(data.origin_url) if data.origin_url else None,
                license_name=data.license_name,
                usage_notes=data.usage_notes,
                approved_for_use=data.approved_for_use,
            )
            session.add(source)
            session.flush()
            return SourceRead.model_validate(source)

    def list_sources(self, limit: int, offset: int) -> list[SourceRead]:
        with self.sessions() as session:
            rows = session.scalars(
                select(Source)
                .order_by(Source.created_at, Source.id)
                .limit(limit)
                .offset(offset)
            )
            return [SourceRead.model_validate(row) for row in rows]

    def approve_source(
        self, source_id: UUID, data: SourceApproval, *, session: Session | None = None
    ) -> SourceRead:
        with (
            self.sessions.begin()
            if session is None
            else nullcontext(session) as session
        ):
            source = session.scalar(
                select(Source).where(Source.id == source_id).with_for_update()
            )
            if source is None:
                raise CatalogError(404, "来源不存在。")
            source.approved_for_use = data.approved_for_use
            if "license_name" in data.model_fields_set:
                source.license_name = data.license_name
            if "usage_notes" in data.model_fields_set:
                source.usage_notes = data.usage_notes
            session.flush()
            return SourceRead.model_validate(source)

    def create_asset(self, data: AssetInput) -> AssetRead:
        with self.sessions.begin() as session:
            if session.get(Source, data.source_id) is None:
                raise CatalogError(404, "来源不存在。")
            asset = Asset(source_id=data.source_id, name=data.name, kind=data.kind)
            session.add(asset)
            session.flush()
            return AssetRead.model_validate(asset)

    def list_assets(self, limit: int, offset: int) -> list[AssetRead]:
        with self.sessions() as session:
            rows = session.scalars(
                select(Asset)
                .order_by(Asset.created_at, Asset.id)
                .limit(limit)
                .offset(offset)
            )
            return [AssetRead.model_validate(row) for row in rows]

    def asset_catalog(
        self,
        q: str | None,
        kind: AssetKind | None,
        status: CatalogStatus | None,
        limit: int,
        offset: int,
        *,
        asset_id: UUID | None = None,
        source_id: UUID | None = None,
    ) -> AssetPage:
        latest = aliased(AssetVersion)
        deliverable = aliased(AssetVersion)
        latest_id = (
            select(AssetVersion.id)
            .where(AssetVersion.asset_id == Asset.id)
            .order_by(AssetVersion.number.desc())
            .limit(1)
            .correlate(Asset)
            .scalar_subquery()
        )
        latest_action = (
            select(PublicationEvent.action)
            .where(PublicationEvent.version_id == latest.id)
            .order_by(PublicationEvent.id.desc())
            .limit(1)
            .correlate(latest)
            .scalar_subquery()
        )
        version_action = (
            select(PublicationEvent.action)
            .where(PublicationEvent.version_id == AssetVersion.id)
            .order_by(PublicationEvent.id.desc())
            .limit(1)
            .correlate(AssetVersion)
            .scalar_subquery()
        )
        deliverable_id = (
            select(AssetVersion.id)
            .where(
                AssetVersion.asset_id == Asset.id,
                version_action == "published",
            )
            .order_by(AssetVersion.number.desc())
            .limit(1)
            .correlate(Asset)
            .scalar_subquery()
        )
        latest_status = case(
            (latest.id.is_(None), "empty"),
            (latest_action.is_not(None), latest_action),
            (latest.quality_status == "passed", "ready"),
            else_="quarantined",
        )
        query = (
            select(Asset, Source, latest, latest_action, deliverable)
            .join(Source, Asset.source_id == Source.id)
            .outerjoin(latest, latest.id == latest_id)
            .outerjoin(deliverable, deliverable.id == deliverable_id)
        )
        count = (
            select(func.count())
            .select_from(Asset)
            .join(Source, Asset.source_id == Source.id)
            .outerjoin(latest, latest.id == latest_id)
        )
        # Escape the LIKE pattern so a user's % and _ remain literal characters.
        if q is not None:
            name = Asset.name.icontains(q, autoescape=True)
            query = query.where(name)
            count = count.where(name)
        if kind is not None:
            query = query.where(Asset.kind == kind)
            count = count.where(Asset.kind == kind)
        if status is not None:
            query = query.where(latest_status == status)
            count = count.where(latest_status == status)
        if asset_id is not None:
            query = query.where(Asset.id == asset_id)
            count = count.where(Asset.id == asset_id)
        if source_id is not None:
            query = query.where(Asset.source_id == source_id)
            count = count.where(Asset.source_id == source_id)
        with self.sessions() as session:
            total = session.scalar(count) or 0
            rows = session.execute(
                query.order_by(Asset.created_at, Asset.id).limit(limit).offset(offset)
            ).all()
            derived = self._derived_deliveries(
                session, [row[0].id for row in rows if self._source_allowed(row[1])]
            )
            items = []
            for row in rows:
                asset, source, last, action, available = cast(
                    tuple[
                        Asset,
                        Source,
                        AssetVersion | None,
                        str | None,
                        AssetVersion | None,
                    ],
                    row,
                )
                items.append(
                    AssetSummary(
                        asset=AssetRead.model_validate(asset),
                        derived_delivery=derived.get(asset.id),
                        source=SourceRead.model_validate(source),
                        latest_version=(
                            self._version_read(last, source, action)
                            if last is not None
                            else None
                        ),
                        deliverable_version=(
                            self._version_read(available, source, "published")
                            if available is not None and self._source_allowed(source)
                            else None
                        ),
                    )
                )
            return AssetPage(items=items, total=total, limit=limit, offset=offset)

    @staticmethod
    def _derived_deliveries(
        session: Session, asset_ids: list[UUID]
    ) -> dict[UUID, DerivedDeliverySummary]:
        """Select publication metadata; opening a result rechecks access and bytes."""
        if not asset_ids:
            return {}
        last_action = (
            select(PublicationEvent.action)
            .where(PublicationEvent.version_id == AssetVersion.id)
            .order_by(PublicationEvent.id.desc())
            .limit(1)
            .correlate(AssetVersion)
            .scalar_subquery()
        )
        citation = (
            select(DocumentCitation.id)
            .where(
                DocumentCitation.release_id == DerivedRelease.id,
                DocumentCitation.input_sha256 == DerivedRelease.manifest_sha256,
            )
            .order_by(DocumentCitation.position, DocumentCitation.id)
            .limit(1)
            .correlate(DerivedRelease)
            .scalar_subquery()
        )
        query = (
            select(
                AssetVersion.asset_id,
                AssetVersion.id.label("version_id"),
                AssetVersion.number,
                DerivedRelease.id.label("release_id"),
                citation.label("citation_id"),
                func.row_number()
                .over(
                    partition_by=AssetVersion.asset_id,
                    order_by=(
                        AssetVersion.number.desc(),
                        DerivedRelease.published_at.desc(),
                        DerivedRelease.id,
                    ),
                )
                .label("rank"),
            )
            .join_from(
                AssetVersion, ProcessingRun, ProcessingRun.version_id == AssetVersion.id
            )
            .join(ProcessingAttempt, ProcessingAttempt.run_id == ProcessingRun.id)
            .join(DerivedRelease, DerivedRelease.attempt_id == ProcessingAttempt.id)
            .join(Asset, Asset.id == AssetVersion.asset_id)
            .join(Source, Source.id == Asset.source_id)
            .where(
                AssetVersion.asset_id.in_(asset_ids),
                Source.approved_for_use.is_(True),
                func.length(func.btrim(Source.license_name)) > 0,
                ProcessingAttempt.status == "succeeded",
                DerivedRelease.withdrawn_at.is_(None),
                last_action.is_distinct_from("withdrawn"),
            )
            .subquery()
        )
        fields = query.c
        # SQLAlchemy loses the column types at the ranked subquery boundary.
        latest = cast(
            Select[UUID, UUID, int, UUID, UUID | None],
            select(
                fields.asset_id,
                fields.version_id,
                fields.number,
                fields.release_id,
                fields.citation_id,
            ).where(fields.rank == 1),
        )
        return {
            asset: DerivedDeliverySummary(
                version_id=version,
                version_number=number,
                release_id=release,
                citation_id=citation_id,
            )
            for asset, version, number, release, citation_id in session.execute(latest)
        }

    def get_asset(self, asset_id: UUID) -> AssetRead:
        with self.sessions() as session:
            return AssetRead.model_validate(self._asset(session, asset_id))

    @staticmethod
    def _asset(session: Session, asset_id: UUID, *, lock: bool = False) -> Asset:
        query = select(Asset).where(Asset.id == asset_id)
        asset = session.scalar(query.with_for_update() if lock else query)
        if asset is None:
            raise CatalogError(404, "资产不存在。")
        return asset

    @staticmethod
    def _version(
        session: Session, version_id: UUID, *, lock: bool = False
    ) -> AssetVersion:
        query = select(AssetVersion).where(AssetVersion.id == version_id)
        version = session.scalar(query.with_for_update() if lock else query)
        if version is None:
            raise CatalogError(404, "版本不存在。")
        return version

    @staticmethod
    def _last_event(session: Session, version_id: UUID) -> PublicationEvent | None:
        return session.scalar(
            select(PublicationEvent)
            .where(PublicationEvent.version_id == version_id)
            .order_by(PublicationEvent.id.desc())
            .limit(1)
        )

    @staticmethod
    def _source_allowed(source: Source) -> bool:
        return source.approved_for_use and bool(
            source.license_name and source.license_name.strip()
        )

    def _view(self, session: Session, version: AssetVersion) -> VersionRead:
        asset = self._asset(session, version.asset_id)
        source = session.get(Source, asset.source_id)
        if source is None:
            raise CatalogError(409, "版本的来源记录缺失。")
        event = self._last_event(session, version.id)
        return self._version_read(version, source, event.action if event else None)

    @classmethod
    def _version_read(
        cls, version: AssetVersion, source: Source, action: str | None
    ) -> VersionRead:
        status = action or (
            "ready" if version.quality_status == "passed" else "quarantined"
        )
        return VersionRead(
            id=version.id,
            asset_id=version.asset_id,
            number=version.number,
            content_sha256=version.content_sha256,
            byte_size=version.byte_size,
            original_filename=version.original_filename,
            media_type=version.media_type,
            upstream_version=version.upstream_version,
            source_published_at=version.source_published_at,
            acquired_at=version.acquired_at,
            quality=QualityReport.model_validate(version.quality_report),
            status=cast(VersionStatus, status),
            download_allowed=status == "published" and cls._source_allowed(source),
        )

    def import_version(
        self,
        asset_id: UUID,
        content: bytes,
        key: str,
        metadata: ImportMetadata,
        *,
        require_source_allowed: bool = False,
        connection: Connection | None = None,
    ) -> VersionRead:
        if not re.fullmatch(r"[A-Za-z0-9._:-]{1,128}", key):
            raise CatalogError(422, "幂等键格式无效。")
        if len(content) > self.max_upload_bytes:
            raise CatalogError(413, "文件超过上传大小限制。")
        sessions = self.sessions
        if connection is not None:
            require_lease(connection)
            sessions = sessionmaker(connection, expire_on_commit=False)
        with sessions() as session:
            kind = cast(AssetKind, self._asset(session, asset_id).kind)
        digest = self.blobs.write(content)
        published_at = metadata.source_published_at
        if published_at is not None:
            published_at = published_at.astimezone(UTC)
        fields = metadata.model_dump(mode="json")
        fields["source_published_at"] = (
            published_at.isoformat() if published_at else None
        )
        fingerprint = hashlib.sha256(
            json.dumps({"hash": digest, **fields}, sort_keys=True).encode("utf-8")
        ).hexdigest()
        media_type, quality = inspect_content(content, kind)
        if connection is not None:
            require_lease(connection)
        with sessions.begin() as session:
            asset = self._asset(session, asset_id, lock=True)
            if require_source_allowed:
                source = session.scalar(
                    select(Source).where(Source.id == asset.source_id).with_for_update()
                )
                if source is None or not self._source_allowed(source):
                    raise CatalogError(403, "来源许可不允许获取原件。")
            existing = session.scalar(
                select(AssetVersion).where(
                    AssetVersion.asset_id == asset_id,
                    AssetVersion.idempotency_key == key,
                )
            )
            if existing is not None:
                if existing.request_digest != fingerprint:
                    raise CatalogError(409, "幂等键已经用于不同的导入请求。")
                return self._view(session, existing)
            maximum = (
                session.scalar(
                    select(func.max(AssetVersion.number)).where(
                        AssetVersion.asset_id == asset_id
                    )
                )
                or 0
            )
            version = AssetVersion(
                asset_id=asset_id,
                number=maximum + 1,
                idempotency_key=key,
                request_digest=fingerprint,
                content_sha256=digest,
                byte_size=len(content),
                original_filename=metadata.filename,
                media_type=media_type,
                upstream_version=metadata.upstream_version,
                source_published_at=published_at,
                quality_status="passed" if quality.passed else "failed",
                quality_report=quality.model_dump(mode="json"),
            )
            session.add(version)
            session.flush()
            return self._view(session, version)

    def get_version(self, version_id: UUID) -> VersionRead:
        with self.sessions() as session:
            return self._view(session, self._version(session, version_id))

    def publication_history(self, version_id: UUID) -> list[PublicationEventRead]:
        with self.sessions() as session:
            self._version(session, version_id)
            return [
                PublicationEventRead(
                    id=row.id,
                    version_id=row.version_id,
                    action=cast(Literal["published", "withdrawn"], row.action),
                    license_name=row.license_name,
                    reason=row.reason,
                    created_at=row.created_at.astimezone(UTC),
                )
                for row in session.scalars(
                    select(PublicationEvent)
                    .where(PublicationEvent.version_id == version_id)
                    .order_by(PublicationEvent.id)
                )
            ]

    def list_versions(
        self, asset_id: UUID, limit: int, offset: int
    ) -> list[VersionRead]:
        with self.sessions() as session:
            self._asset(session, asset_id)
            rows = session.scalars(
                select(AssetVersion)
                .where(AssetVersion.asset_id == asset_id)
                .order_by(AssetVersion.number.desc())
                .limit(limit)
                .offset(offset)
            )
            return [self._view(session, row) for row in rows]

    def latest_published(self, asset_id: UUID) -> VersionRead:
        with self.sessions() as session:
            asset = self._asset(session, asset_id)
            source = session.get(Source, asset.source_id)
            if source is None or not self._source_allowed(source):
                raise CatalogError(404, "没有当前允许交付的已发布版本。")
            action = (
                select(PublicationEvent.action)
                .where(PublicationEvent.version_id == AssetVersion.id)
                .order_by(PublicationEvent.id.desc())
                .limit(1)
                .scalar_subquery()
            )
            version = session.scalar(
                select(AssetVersion)
                .where(AssetVersion.asset_id == asset_id, action == "published")
                .order_by(AssetVersion.number.desc())
                .limit(1)
            )
            if version is None:
                raise CatalogError(404, "没有当前允许交付的已发布版本。")
            return self._view(session, version)

    def publish(self, version_id: UUID) -> VersionRead:
        with self.sessions.begin() as session:
            version = self._version(session, version_id)
            asset = self._asset(session, version.asset_id)
            source = session.scalar(
                select(Source).where(Source.id == asset.source_id).with_for_update()
            )
            # 原件与派生发布使用同一锁顺序：来源→输入版本。
            version = self._version(session, version_id, lock=True)
            if source is None or not self._source_allowed(source):
                raise CatalogError(409, "来源未批准使用或许可不明确，不能发布。")
            if version.quality_status != "passed":
                raise CatalogError(409, "质量检查失败的版本不能发布。")
            self.blobs.verify(version.content_sha256, version.byte_size)
            event = self._last_event(session, version_id)
            if event is not None and event.action == "withdrawn":
                raise CatalogError(409, "撤回版本不能再次发布，请登记新的导入版本。")
            if event is None:
                session.add(
                    PublicationEvent(
                        version_id=version_id,
                        action="published",
                        license_name=source.license_name,
                    )
                )
                session.flush()
            return self._view(session, version)

    def withdraw(self, version_id: UUID, reason: str) -> VersionRead:
        with self.sessions.begin() as session:
            version = self._version(session, version_id, lock=True)
            event = self._last_event(session, version_id)
            if event is None:
                raise CatalogError(409, "只有已发布版本可以撤回。")
            if event.action != "withdrawn":
                session.add(
                    PublicationEvent(
                        version_id=version_id,
                        action="withdrawn",
                        reason=reason,
                        license_name=event.license_name,
                    )
                )
                session.flush()
            return self._view(session, version)

    def download(self, version_id: UUID) -> tuple[Path, VersionRead]:
        with self.sessions() as session:
            view = self._view(session, self._version(session, version_id))
            if not view.download_allowed:
                raise CatalogError(409, "该版本当前不允许下载。")
            return self.blobs.verify(view.content_sha256, view.byte_size), view
