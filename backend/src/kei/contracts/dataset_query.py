"""Fixed COCO selections over a reviewed release."""

from datetime import datetime
from typing import Annotated, Literal
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

SelectionDigest = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]
FilterValue = Annotated[str, Field(min_length=1)]


class DatasetFilter(BaseModel):
    model_config = ConfigDict(extra="forbid")

    category: FilterValue | None = None
    split: FilterValue | None = None


class DatasetQuery(DatasetFilter):
    offset: int = Field(default=0, ge=0)
    limit: int = Field(default=12, ge=1, le=24)
    expected_sha256: SelectionDigest | None = None


class DatasetDelivery(DatasetFilter):
    expected_sha256: SelectionDigest


class DatasetQuality(BaseModel):
    scope: str
    validation_status: Literal["passed"]
    warning_count: int


class DatasetCategory(BaseModel):
    id: int
    name: str


class PublishedDataset(BaseModel):
    id: UUID
    asset_id: UUID
    title: str
    format: Literal["coco"] = "coco"
    version_id: UUID
    version_number: int
    review_id: UUID
    manifest_sha256: SelectionDigest
    published_at: datetime
    source_id: UUID
    source_name: str
    license_name: str
    usage_notes: str | None
    quality: DatasetQuality
    categories: list[str]
    splits: dict[str, list[DatasetCategory]]


class DatasetLocation(BaseModel):
    path: str
    pointer: str


class DatasetAnnotation(BaseModel):
    id: int
    category_id: int
    bbox: tuple[int | float, int | float, int | float, int | float]
    source: DatasetLocation


class DatasetMember(BaseModel):
    id: UUID
    image_id: int
    split: str
    path: str
    width: int = Field(gt=0)
    height: int = Field(gt=0)
    byte_size: int = Field(gt=0, le=32 * 1024**2)
    content_sha256: SelectionDigest
    source: DatasetLocation
    annotations: list[DatasetAnnotation]


class DatasetManifest(BaseModel):
    dataset: PublishedDataset
    scope: DatasetFilter
    members: list[DatasetMember]
    total: int
    result_sha256: SelectionDigest


class DatasetResult(DatasetManifest):
    offset: int
    limit: int
