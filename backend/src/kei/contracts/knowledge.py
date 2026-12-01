"""Read contracts for indexed, individually addressable evidence."""

from datetime import datetime
from uuid import UUID

from pydantic import BaseModel

from kei.contracts.catalog import QualityReport


class CitationLocation(BaseModel):
    text_ref: str | None = None
    page: int | None = None
    block: int | None = None
    paragraph: int | None = None
    bbox: tuple[float, float, float, float] | None = None
    char_start: int
    char_end: int


class IndexRead(BaseModel):
    generation: UUID
    indexer_version: str
    built_at: datetime


class IndexBuild(IndexRead):
    indexed_documents: int
    unlocated_documents: int


class CitationRead(BaseModel):
    id: UUID
    asset_id: UUID
    title: str
    filename: str
    version_id: UUID
    version_number: int
    derived_release_id: UUID | None
    derived_review_id: UUID | None
    input_sha256: str
    published_at: datetime
    source_id: UUID
    source_name: str
    license_name: str
    usage_notes: str | None
    original_quality: QualityReport
    location: CitationLocation
    excerpt: str


class DocumentSearch(BaseModel):
    index: IndexRead | None
    results: list[CitationRead]
