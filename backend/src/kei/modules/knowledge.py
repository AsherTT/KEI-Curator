"""Search and deliver fixed evidence from currently available document releases."""

import json
import zipfile
from collections.abc import Callable
from dataclasses import dataclass
from datetime import datetime
from itertools import batched
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid4, uuid5

from sqlalchemy import and_, case, delete, func, insert, or_, select
from sqlalchemy.orm import Session

from kei.adapters.blobs import BlobIntegrityError
from kei.adapters.database import (
    Asset,
    AssetVersion,
    DerivedRelease,
    DocumentCitation,
    DocumentIndex,
    ProcessingAttempt,
    ProcessingRun,
    PublicationEvent,
    Source,
    utc_now,
)
from kei.adapters.leases import lease_key
from kei.contracts.catalog import QualityReport
from kei.contracts.knowledge import (
    CitationLocation,
    CitationRead,
    DocumentSearch,
    IndexBuild,
    IndexRead,
)
from kei.modules.catalog import Catalog, CatalogError
from kei.modules.releases import ReleaseError, Releases
from kei.processing.knowledge import (
    INDEXER_VERSION,
    grams,
    normalize,
    pdf_fragments,
    text_fragments,
)

INDEX_LOCK = lease_key(b"document-index", UUID(int=1))
UNAVAILABLE = "此引用的版本、许可或内容当前不可用。"
DeliveryFailure = (CatalogError, ReleaseError, BlobIntegrityError)


class KnowledgeError(Exception):
    def __init__(self, status: int, detail: str) -> None:
        self.status, self.detail = status, detail


@dataclass(frozen=True)
class PublishedData:
    asset: Asset
    version: AssetVersion
    source: Source
    published_at: datetime
    release: DerivedRelease | None = None

    @property
    def target(self) -> UUID:
        return self.release.id if self.release else self.version.id

    @property
    def input_sha256(self) -> str:
        return (
            self.release.manifest_sha256
            if self.release
            else self.version.content_sha256
        )


def published_data(
    session: Session,
    *,
    indexed: bool = False,
    target: UUID | None = None,
    kind: str = "text",
    media_types: tuple[str, ...] = ("text/plain", "text/plain; charset=utf-8"),
    processor: str = "docling-pdf",
) -> list[PublishedData]:
    last_event = (
        select(PublicationEvent.id)
        .where(PublicationEvent.version_id == AssetVersion.id)
        .order_by(PublicationEvent.id.desc())
        .limit(1)
        .correlate(AssetVersion)
        .scalar_subquery()
    )
    permitted = (
        Asset.kind == kind,
        Source.approved_for_use.is_(True),
        func.length(func.btrim(Source.license_name)) > 0,
    )
    raw = (
        select(Asset, AssetVersion, Source, PublicationEvent.created_at)
        .select_from(Asset)
        .join(AssetVersion, AssetVersion.asset_id == Asset.id)
        .join(Source, Source.id == Asset.source_id)
        .join(PublicationEvent, PublicationEvent.id == last_event)
        .where(
            *permitted,
            AssetVersion.media_type.in_(media_types),
            AssetVersion.quality_status == "passed",
            PublicationEvent.action == "published",
        )
    )
    derived = (
        select(Asset, AssetVersion, Source, DerivedRelease.published_at, DerivedRelease)
        .select_from(Asset)
        .join(AssetVersion, AssetVersion.asset_id == Asset.id)
        .join(Source, Source.id == Asset.source_id)
        .join(ProcessingRun, ProcessingRun.version_id == AssetVersion.id)
        .join(ProcessingAttempt, ProcessingAttempt.run_id == ProcessingRun.id)
        .join(DerivedRelease, DerivedRelease.attempt_id == ProcessingAttempt.id)
        .outerjoin(PublicationEvent, PublicationEvent.id == last_event)
        .where(
            *permitted,
            ProcessingRun.processor_name == processor,
            ProcessingAttempt.status == "succeeded",
            DerivedRelease.withdrawn_at.is_(None),
            or_(
                PublicationEvent.action.is_(None),
                PublicationEvent.action != "withdrawn",
            ),
        )
    )
    if indexed:
        raw = raw.where(
            AssetVersion.id.in_(
                select(DocumentCitation.version_id).where(
                    DocumentCitation.release_id.is_(None)
                )
            )
        )
        derived = derived.where(
            DerivedRelease.id.in_(select(DocumentCitation.release_id))
        )
    if target is not None:
        raw = raw.where(AssetVersion.id == target)
        derived = derived.where(DerivedRelease.id == target)
    originals = [PublishedData(*row) for row in session.execute(raw)]
    derivatives = [PublishedData(*row) for row in session.execute(derived)]
    # Match the same whitespace rule as the catalogue even for older rows.
    return [
        document
        for document in originals + derivatives
        if document.source.license_name and document.source.license_name.strip()
    ]


def _citation(entry: DocumentCitation, document: PublishedData) -> CitationRead:
    license_name = document.source.license_name
    if not license_name or not license_name.strip():
        raise KnowledgeError(409, UNAVAILABLE)
    return CitationRead(
        id=entry.id,
        asset_id=document.asset.id,
        title=document.asset.name,
        filename=document.version.original_filename,
        version_id=document.version.id,
        version_number=document.version.number,
        derived_release_id=document.release.id if document.release else None,
        derived_review_id=document.release.review_id if document.release else None,
        input_sha256=entry.input_sha256,
        published_at=document.published_at,
        source_id=document.source.id,
        source_name=document.source.name,
        license_name=license_name,
        usage_notes=document.source.usage_notes,
        original_quality=QualityReport.model_validate(document.version.quality_report),
        location=CitationLocation.model_validate(entry.locator),
        excerpt=entry.excerpt,
    )


class Knowledge:
    def __init__(self, catalog: Catalog, releases: Releases) -> None:
        self.catalog, self.releases = catalog, releases
        self.sessions = catalog.sessions

    def verify_delivery(
        self, document: PublishedData, unavailable: str = UNAVAILABLE
    ) -> Path:
        if document.release is not None:
            path, release = self.releases.download(document.release.id)
            unchanged = (
                release.version_id == document.version.id
                and release.manifest_sha256 == document.input_sha256
            )
        else:
            path, version = self.catalog.download(document.version.id)
            unchanged = version.content_sha256 == document.input_sha256
        if not unchanged:
            raise KnowledgeError(409, unavailable)
        return path

    def _current(self, document: PublishedData) -> PublishedData | None:
        try:
            self.verify_delivery(document)
        except (*DeliveryFailure, KnowledgeError):
            return None
        # Verify the database decision again after checking immutable bytes.
        with self.sessions() as session:
            return next(
                (
                    current
                    for current in published_data(session, target=document.target)
                    if current.input_sha256 == document.input_sha256
                ),
                None,
            )

    def rebuild(self) -> IndexBuild:
        with self.sessions.begin() as session:
            if not session.scalar(select(func.pg_try_advisory_xact_lock(INDEX_LOCK))):
                raise KnowledgeError(409, "索引正在更新，请稍后重试。")
            documents = published_data(session)
            session.execute(delete(DocumentCitation))
            indexed = unlocated = 0
            for document in documents:
                seen: set[UUID] = set()
                try:
                    path = self.verify_delivery(document)
                    fragments = (
                        pdf_fragments(path)
                        if document.release
                        else text_fragments(path)
                    )
                    count = 0
                    for batch in batched(enumerate(fragments, start=1), 128):
                        rows = []
                        for position, fragment in batch:
                            identity = json.dumps(
                                fragment.location.model_dump(mode="json"),
                                sort_keys=True,
                                separators=(",", ":"),
                            )
                            searchable = normalize(
                                f"{document.asset.name} "
                                f"{document.version.original_filename} "
                                f"{fragment.excerpt}"
                            )
                            citation_id = uuid5(
                                NAMESPACE_URL,
                                f"kei:{INDEXER_VERSION}:{document.target}:"
                                f"{document.input_sha256}:{identity}",
                            )
                            if citation_id in seen:
                                continue
                            seen.add(citation_id)
                            rows.append(
                                {
                                    "id": citation_id,
                                    "version_id": document.version.id,
                                    "release_id": document.release.id
                                    if document.release
                                    else None,
                                    "input_sha256": document.input_sha256,
                                    "position": position,
                                    "locator": fragment.location.model_dump(
                                        mode="json"
                                    ),
                                    "excerpt": fragment.excerpt,
                                    "searchable": searchable,
                                    "grams": sorted(grams(searchable)),
                                }
                            )
                        if rows:
                            session.execute(insert(DocumentCitation), rows)
                            count += len(rows)
                except DeliveryFailure as error:
                    if not published_data(session, target=document.target):
                        continue
                    raise KnowledgeError(
                        409, "发布内容完整性检查失败，已保留原索引。"
                    ) from error
                except (OSError, ValueError, KeyError, zipfile.BadZipFile) as error:
                    raise KnowledgeError(
                        409, "文档定位数据无法读取，已保留原索引。"
                    ) from error
                indexed += int(count > 0)
                unlocated += int(count == 0)
            state = IndexBuild(
                generation=uuid4(),
                indexer_version=INDEXER_VERSION,
                built_at=utc_now(),
                indexed_documents=indexed,
                unlocated_documents=unlocated,
            )
            session.merge(
                DocumentIndex(
                    slot=1,
                    generation=state.generation,
                    built_at=state.built_at,
                    indexer_version=state.indexer_version,
                )
            )
            return state

    def search(
        self,
        query: str,
        limit: int,
        *,
        checkpoint: Callable[[], None] | None = None,
        target: UUID | None = None,
    ) -> DocumentSearch:
        terms = list(dict.fromkeys(normalize(query).split()))
        if not terms or "\x00" in query:
            raise KnowledgeError(422, "请输入有效的检索关键词。")
        needed = sorted(
            {gram for term in terms for gram in grams(term, (min(len(term), 3),))}
        )
        with self.sessions() as session:
            session.connection(execution_options={"isolation_level": "REPEATABLE READ"})
            state = session.get(DocumentIndex, 1)
            if state is None:
                return DocumentSearch(index=None, results=[])
            index = IndexRead(
                generation=state.generation,
                indexer_version=state.indexer_version,
                built_at=state.built_at,
            )
            versions: dict[UUID, list[PublishedData]] = {}
            documents: dict[UUID, PublishedData] = {}
            for document in sorted(
                published_data(session, indexed=True, target=target),
                key=lambda item: (item.version.number, item.published_at, item.target),
                reverse=True,
            ):
                versions.setdefault(document.asset.id, []).append(document)
                documents[document.target] = document
            if not documents:
                return DocumentSearch(index=index, results=[])
            matching = (
                select(DocumentCitation)
                .where(
                    func.coalesce(
                        DocumentCitation.release_id, DocumentCitation.version_id
                    ).in_(list(documents)),
                    DocumentCitation.grams.contains(needed),
                    *(
                        func.strpos(DocumentCitation.searchable, term) > 0
                        for term in terms
                    ),
                )
                .order_by(
                    case(
                        (
                            and_(
                                *(
                                    func.strpos(
                                        func.lower(DocumentCitation.excerpt), term
                                    )
                                    > 0
                                    for term in terms
                                )
                            ),
                            0,
                        ),
                        else_=1,
                    ),
                    DocumentCitation.position,
                    DocumentCitation.id,
                )
            )
            batch_size = max(limit, 32)
            page = list(session.scalars(matching.limit(batch_size)))

        available: dict[UUID, PublishedData | None] = {}
        result: list[CitationRead] = []
        offset = 0
        while page:
            for entry in page:
                if checkpoint:
                    checkpoint()
                target = entry.release_id or entry.version_id
                asset_id = documents[target].asset.id
                if asset_id not in available:
                    available[asset_id] = next(
                        (
                            current
                            for current in map(self._current, versions[asset_id])
                            if current is not None
                        ),
                        None,
                    )
                current = available[asset_id]
                if (
                    current is None
                    or current.target != target
                    or current.input_sha256 != entry.input_sha256
                ):
                    continue
                result.append(_citation(entry, current))
                if len(result) == limit:
                    return DocumentSearch(index=index, results=result)
            if len(page) < batch_size:
                break
            offset += len(page)
            # Resume the scan only against the same index snapshot's ordering.
            with self.sessions() as session:
                session.connection(
                    execution_options={"isolation_level": "REPEATABLE READ"}
                )
                generation = session.scalar(
                    select(DocumentIndex.generation).where(DocumentIndex.slot == 1)
                )
                if generation != index.generation:
                    raise KnowledgeError(409, "索引已更新，请重试检索。")
                page = list(session.scalars(matching.offset(offset).limit(batch_size)))
        return DocumentSearch(index=index, results=result)

    def citation(self, citation_id: UUID) -> CitationRead:
        with self.sessions() as session:
            entry = session.get(DocumentCitation, citation_id)
            if entry is None:
                raise KnowledgeError(404, "固定引用不存在或索引尚未包含该引用。")
            candidates = published_data(
                session, target=entry.release_id or entry.version_id
            )
        document = next(
            (item for item in candidates if item.input_sha256 == entry.input_sha256),
            None,
        )
        current = self._current(document) if document else None
        if current is None:
            raise KnowledgeError(409, UNAVAILABLE)
        return _citation(entry, current)
