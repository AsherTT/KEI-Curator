from datetime import datetime
from typing import Any, Literal
from uuid import UUID

from pydantic import BaseModel, Field, StrictBool, StrictInt, model_validator

from kei.contracts.catalog import InputModel

AttemptStatus = Literal["queued", "running", "succeeded", "failed", "interrupted"]


class ManifestConfig(InputModel):
    include_filename: StrictBool = True


class PdfConfig(InputModel):
    ocr_mode: Literal["off", "auto", "force"] = "auto"
    max_pages: StrictInt = Field(default=10, ge=1, le=20)
    timeout_seconds: StrictInt = Field(default=180, ge=1, le=300)


class SheetContext(InputModel):
    unit: str | None = Field(default=None, min_length=1, max_length=100)
    period: str | None = Field(default=None, min_length=1, max_length=200)


class XlsxConfig(InputModel):
    max_sheets: StrictInt = Field(default=50, ge=1, le=50)
    max_cells: StrictInt = Field(default=100_000, ge=1, le=100_000)
    timeout_seconds: StrictInt = Field(default=60, ge=1, le=120)
    sheet_context: dict[str, SheetContext] = Field(default_factory=dict, max_length=50)


class CocoSplit(InputModel):
    annotations: str = Field(min_length=1, max_length=512)
    images: str = Field(min_length=1, max_length=512)


class AnnotationConfig(InputModel):
    format: Literal["coco", "yolo"]
    max_images: StrictInt = Field(default=500, ge=1, le=500)
    max_annotations: StrictInt = Field(default=50_000, ge=1, le=50_000)
    timeout_seconds: StrictInt = Field(default=60, ge=1, le=120)
    coco_splits: dict[str, CocoSplit] = Field(default_factory=dict, max_length=10)
    yolo_yaml: str | None = Field(default=None, min_length=1, max_length=512)
    roboflow_yolo_layout: Literal[True] | None = Field(
        default=None, exclude_if=lambda value: value is None
    )

    @model_validator(mode="after")
    def select_format(self) -> "AnnotationConfig":
        if self.format == "coco" and (
            not self.coco_splits or self.yolo_yaml is not None
        ):
            raise ValueError("COCO需要声明split与标注/图片位置，不混用YOLO配置。")
        if self.format == "yolo" and (self.coco_splits or self.yolo_yaml is None):
            raise ValueError("YOLO需要声明包内YAML位置，不混用COCO配置。")
        if self.roboflow_yolo_layout and (
            self.format != "yolo" or self.yolo_yaml != "data.yaml"
        ):
            raise ValueError("Roboflow路径适配仅用于根目录data.yaml的YOLO包。")
        return self


class ProcessingRequest(InputModel):
    processor_name: Literal[
        "input-manifest", "docling-pdf", "xlsx-semantic", "detection-package"
    ] = "input-manifest"
    processor_version: Literal["1", "2.150.0", "3.1.5"] = "1"
    config: ManifestConfig | PdfConfig | XlsxConfig | AnnotationConfig = Field(
        default_factory=ManifestConfig
    )

    @model_validator(mode="before")
    @classmethod
    def select_processor_config(cls, value: Any) -> Any:
        if not isinstance(value, dict):
            return value
        data = value.copy()
        processor = data.get("processor_name", "input-manifest")
        config_type: (
            type[ManifestConfig]
            | type[PdfConfig]
            | type[XlsxConfig]
            | type[AnnotationConfig]
        )
        if processor == "input-manifest":
            version, config_type = "1", ManifestConfig
        elif processor == "docling-pdf":
            version, config_type = "2.150.0", PdfConfig
        elif processor == "xlsx-semantic":
            version, config_type = "3.1.5", XlsxConfig
        elif processor == "detection-package":
            version, config_type = "1", AnnotationConfig
        else:
            raise ValueError("未知加工处理器。")
        if data.get("processor_version", version) != version:
            raise ValueError("加工处理器版本不匹配。")
        data.setdefault("processor_version", version)
        data["config"] = config_type.model_validate(data.get("config", {}))
        return data


class ProcessingArtifactRead(BaseModel):
    id: UUID
    name: str
    kind: str
    content_sha256: str
    byte_size: int
    media_type: str
    source_locator: dict[str, Any]
    available: bool
    availability_error: str | None


class ProcessingAttemptRead(BaseModel):
    id: UUID
    number: int
    status: AttemptStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_code: str | None
    error_message: str | None
    quality_report: dict[str, Any]
    resources: dict[str, Any]
    artifacts: list[ProcessingArtifactRead]


class ProcessingRunRead(BaseModel):
    id: UUID
    version_id: UUID
    input_sha256: str
    input_byte_size: int
    processor_name: str
    processor_version: str
    rule_version: str
    model_name: str | None
    model_revision: str | None
    config: dict[str, Any]
    config_sha256: str
    created_at: datetime
    status: AttemptStatus
    attempts: list[ProcessingAttemptRead]
