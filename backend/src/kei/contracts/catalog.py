import re
from datetime import datetime
from typing import Literal
from uuid import UUID

from pydantic import (
    AnyHttpUrl,
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

AssetKind = Literal["text", "table", "image"]
VersionStatus = Literal["ready", "quarantined", "published", "withdrawn"]
CatalogStatus = VersionStatus | Literal["empty"]


class InputModel(BaseModel):
    model_config = ConfigDict(extra="forbid", str_strip_whitespace=True)


class SourceInput(InputModel):
    name: str = Field(min_length=1, max_length=200)
    origin_url: AnyHttpUrl | None = None
    license_name: str | None = Field(default=None, min_length=1, max_length=200)
    usage_notes: str | None = Field(default=None, max_length=2000)
    approved_for_use: bool = False

    @model_validator(mode="after")
    def approval_requires_license(self) -> "SourceInput":
        if self.approved_for_use and not self.license_name:
            raise ValueError("批准使用前需要明确许可。")
        return self


class SourceRead(SourceInput):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


class SourceApproval(InputModel):
    approved_for_use: bool
    license_name: str | None = Field(default=None, min_length=1, max_length=200)
    usage_notes: str | None = Field(default=None, max_length=2000)

    @model_validator(mode="after")
    def approval_requires_license(self) -> "SourceApproval":
        if self.approved_for_use and not self.license_name:
            raise ValueError("批准使用前需要明确许可。")
        return self


class AssetInput(InputModel):
    source_id: UUID
    name: str = Field(min_length=1, max_length=200)
    kind: AssetKind


class AssetRead(AssetInput):
    model_config = ConfigDict(from_attributes=True)
    id: UUID
    created_at: datetime


class ImportMetadata(InputModel):
    filename: str = Field(min_length=1, max_length=255)
    upstream_version: str | None = Field(default=None, min_length=1, max_length=200)
    source_published_at: AwareDatetime | None = None

    @field_validator("filename")
    @classmethod
    def filename_is_display_name(cls, value: str) -> str:
        if value in (".", "..") or re.search(r"[\\/:\x00-\x1f\x7f]", value):
            raise ValueError("文件名不能是路径或包含控制字符。")
        return value


class QualityCheck(BaseModel):
    code: str
    passed: bool
    detail: str


class QualityReport(BaseModel):
    rule_version: str = "m1-basic-4"
    passed: bool
    checks: list[QualityCheck]
    scope: str = "仅验证文件基础完整性，不证明事实、来源或标签语义正确。"


class VersionRead(BaseModel):
    id: UUID
    asset_id: UUID
    number: int
    content_sha256: str
    byte_size: int
    original_filename: str
    media_type: str
    upstream_version: str | None
    source_published_at: AwareDatetime | None
    acquired_at: datetime
    quality: QualityReport
    status: VersionStatus
    download_allowed: bool


class DerivedDeliverySummary(BaseModel):
    release_id: UUID
    version_id: UUID
    version_number: int
    citation_id: UUID | None


class AssetSummary(BaseModel):
    asset: AssetRead
    source: SourceRead
    latest_version: VersionRead | None
    deliverable_version: VersionRead | None
    derived_delivery: DerivedDeliverySummary | None = None


class AssetPage(BaseModel):
    items: list[AssetSummary]
    total: int
    limit: int
    offset: int


class Withdrawal(InputModel):
    reason: str = Field(min_length=1, max_length=2000)


class PublicationEventRead(BaseModel):
    id: int
    version_id: UUID
    action: Literal["published", "withdrawn"]
    license_name: str | None
    reason: str | None
    created_at: datetime
