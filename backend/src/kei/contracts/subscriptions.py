"""订阅目标、可信检查结果与持久发现记录的显式契约。"""

import re
from datetime import UTC, datetime
from typing import Annotated, Any, Literal
from urllib.parse import urlsplit
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    StrictBool,
    StrictInt,
    field_validator,
    model_validator,
)

from kei.contracts.catalog import AssetKind, InputModel

CheckStatus = Literal["queued", "running", "succeeded", "failed", "interrupted"]
AcquisitionStatus = Literal[
    "not_requested", "queued", "running", "succeeded", "failed", "interrupted"
]
RoboflowFormat = Literal["coco", "yolov5pytorch"]
RoboflowSplit = Literal["train", "valid", "test"]
RoboflowCount = Annotated[StrictInt, Field(ge=0, le=1_000_000_000)]
RoboflowSha = Annotated[str, Field(pattern=r"^[0-9a-f]{64}$")]


def _safe_path(value: str) -> str:
    if not re.fullmatch(r"[A-Za-z0-9._/-]+", value) or any(
        part in ("", ".", "..") for part in value.split("/")
    ):
        raise ValueError("目标必须是安全相对标识，不能包含网址或路径跳转。")
    return value


class TargetInput(InputModel):
    @model_validator(mode="before")
    @classmethod
    def no_control_characters(cls, value: Any) -> Any:
        if isinstance(value, dict):
            for field_value in value.values():
                if isinstance(field_value, str) and re.search(
                    r"[\x00-\x1f\x7f]", field_value
                ):
                    raise ValueError("目标不能包含控制字符。")
        return value


class OfficialTarget(TargetInput):
    kind: Literal["official_http"]
    resource: str = Field(min_length=1, max_length=500)

    @field_validator("resource")
    @classmethod
    def safe_resource(cls, value: str) -> str:
        return _safe_path(value)


class HuggingFaceTarget(TargetInput):
    kind: Literal["huggingface"]
    repo_id: str = Field(min_length=1, max_length=200)
    path: str = Field(min_length=1, max_length=500)
    revision: str = Field(default="main", min_length=1, max_length=200)

    @field_validator("repo_id")
    @classmethod
    def safe_repository(cls, value: str) -> str:
        _safe_path(value)
        if len(value.split("/")) != 2:
            raise ValueError("仓库标识必须是 owner/repo。")
        return value

    @field_validator("path", "revision")
    @classmethod
    def safe_path(cls, value: str) -> str:
        return _safe_path(value)


class RoboflowTarget(TargetInput):
    kind: Literal["roboflow"]
    workspace: str = Field(min_length=1, max_length=100)
    project: str = Field(min_length=1, max_length=100)
    format: Literal["coco", "yolov5"] = "coco"

    @field_validator("workspace", "project")
    @classmethod
    def safe_slug(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9]+(?:[A-Za-z0-9_-]*[A-Za-z0-9])?", value):
            raise ValueError("工作区和项目必须是安全 slug。")
        return value

    @property
    def export_format(self) -> RoboflowFormat:
        return "coco" if self.format == "coco" else "yolov5pytorch"


SubscriptionTarget = Annotated[
    OfficialTarget | HuggingFaceTarget | RoboflowTarget,
    Field(discriminator="kind"),
]


class SubscriptionCreate(InputModel):
    name: str = Field(min_length=1, max_length=200)
    source_id: UUID
    asset_id: UUID | None = None
    new_asset_name: str | None = Field(default=None, min_length=1, max_length=200)
    target: SubscriptionTarget
    schedule: Literal["manual", "daily"] = "manual"
    timezone: Literal["Asia/Shanghai"] = "Asia/Shanghai"

    @model_validator(mode="after")
    def one_destination(self) -> "SubscriptionCreate":
        if (self.asset_id is None) == (self.new_asset_name is None):
            raise ValueError("请选择已有目标资产或填写新资产名称。")
        return self

    @field_validator("name", mode="before")
    @classmethod
    def no_control_characters(cls, value: Any) -> Any:
        if isinstance(value, str) and re.search(r"[\x00-\x1f\x7f]", value):
            raise ValueError("订阅名不能包含控制字符。")
        return value


class SubscriptionUpdate(InputModel):
    enabled: bool


class _ReadModel(BaseModel):
    @field_validator("*", mode="after")
    @classmethod
    def utc_datetimes(cls, value: Any) -> Any:
        if isinstance(value, datetime):
            return value.astimezone(UTC)
        return value


class SubscriptionRead(_ReadModel):
    id: UUID
    name: str
    source_id: UUID
    asset_id: UUID
    target: SubscriptionTarget
    schedule: Literal["manual", "daily"]
    timezone: Literal["Asia/Shanghai"]
    enabled: bool
    checkpoint_revision: int
    last_checked_at: datetime | None
    created_at: datetime
    source_allowed: bool
    connector_status: Literal["not_connected", "ready"] = "not_connected"
    source_name: str | None = None
    asset_name: str | None = None
    source_retry_not_before: datetime | None = None


class OfficialResourceRead(BaseModel):
    key: str
    origin_url: str
    filename: str
    asset_kind: AssetKind


class SubscriptionOptionsRead(BaseModel):
    official_resources: list[OfficialResourceRead]
    roboflow_configured: bool


class CheckAttemptRead(_ReadModel):
    id: UUID
    number: int
    status: CheckStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_code: str | None
    error_message: str | None
    retry_not_before: datetime | None = None
    scheduler_run_id: UUID | None = None


class HttpSnapshot(InputModel):
    model_config = ConfigDict(
        extra="forbid", revalidate_instances="always", str_strip_whitespace=False
    )

    requested_url: str = Field(min_length=1, max_length=1000)
    final_url: str = Field(min_length=1, max_length=1000)
    filename: str = Field(min_length=1, max_length=255)
    content_sha256: str = Field(pattern=r"^[0-9a-f]{64}$")
    byte_size: int = Field(ge=1, le=10 * 1024 * 1024)
    media_type: str = Field(min_length=1, max_length=200)
    etag: str | None = Field(default=None, max_length=500)
    last_modified: str | None = Field(default=None, max_length=500)
    fetched_at: AwareDatetime
    status: Literal[200] = 200

    @field_validator("requested_url", "final_url")
    @classmethod
    def safe_https_url(cls, value: str) -> str:
        # 片段与控制字符一律拒绝。
        if re.search(r"[\s\\#\x00-\x1f\x7f]", value):
            raise ValueError("响应网址必须是无片段或控制字符的 HTTPS 地址。")
        try:
            parsed = urlsplit(value)
            allowed = (
                parsed.scheme == "https"
                and parsed.hostname is not None
                and parsed.username is None
                and parsed.password is None
                and parsed.port in (None, 443)
            )
        except ValueError as error:
            raise ValueError("响应网址必须是无认证信息的 HTTPS 地址。") from error
        if not allowed:
            raise ValueError("响应网址必须是无认证信息的 HTTPS 地址。")
        # query 仅允许用于受控缓存跳转；具体形态由连接器在实现层严格校验，
        # 契约层只拒绝明显越界的超长查询串。
        if parsed.query and len(parsed.query) > 2000:
            raise ValueError("响应网址的查询串超出受控长度。")
        return value

    @field_validator("filename")
    @classmethod
    def filename_is_display_name(cls, value: str) -> str:
        if value in (".", "..") or re.search(r"[\\/:\x00-\x1f\x7f]", value):
            raise ValueError("文件名不能是路径或包含控制字符。")
        return value


class RoboflowOperation(InputModel):
    enabled: StrictBool | None = None
    width: Annotated[StrictInt, Field(gt=0, le=100_000)] | None = None
    height: Annotated[StrictInt, Field(gt=0, le=100_000)] | None = None
    format: (
        Literal[
            "Stretch to",
            "Fit within",
            "Fill (center crop)",
            "Fit (black edges)",
            "Fit (white edges)",
            "Fit (reflect edges)",
        ]
        | None
    ) = None
    horizontal: StrictBool | None = None
    vertical: StrictBool | None = None
    brighten: StrictBool | None = None
    darken: StrictBool | None = None
    percent: Annotated[float, Field(strict=True, ge=0, le=100)] | None = None
    degrees: Annotated[float, Field(strict=True, ge=-360, le=360)] | None = None
    pixels: Annotated[float, Field(strict=True, ge=0, le=100)] | None = None
    min: Annotated[float, Field(strict=True, ge=-360, le=360)] | None = None
    max: Annotated[float, Field(strict=True, ge=-360, le=360)] | None = None
    versions: Annotated[StrictInt, Field(gt=0, le=1000)] | None = None


class RoboflowMetadata(InputModel):
    images: RoboflowCount
    splits: dict[RoboflowSplit, RoboflowCount] = Field(default_factory=dict)
    project_classes: dict[
        Annotated[str, Field(min_length=1, max_length=100, pattern=r"^[\w .()+-]+$")],
        RoboflowCount,
    ] = Field(default_factory=dict, max_length=100)
    preprocessing: dict[
        Literal["resize", "auto-orient", "grayscale", "crop", "contrast"],
        RoboflowOperation,
    ] = Field(default_factory=dict)
    augmentation: dict[
        Literal[
            "image",
            "rotate",
            "blur",
            "brightness",
            "flip",
            "crop",
            "exposure",
            "noise",
            "shear",
            "saturation",
            "hue",
        ],
        RoboflowOperation,
    ] = Field(default_factory=dict)


class RoboflowPackage(InputModel):
    filename: str = Field(
        pattern=r"^[A-Za-z0-9_-]{1,100}-v[1-9][0-9]{0,8}-(coco|yolov5pytorch)\.zip$"
    )
    content_sha256: RoboflowSha
    byte_size: Annotated[StrictInt, Field(ge=1, le=10 * 1024**2)]
    media_type: Literal["application/zip"] = "application/zip"
    fetched_at: AwareDatetime
    manifest_sha256: RoboflowSha
    manifest_byte_size: Annotated[StrictInt, Field(ge=1, le=8 * 1024**2)]
    images_by_split: dict[RoboflowSplit, Annotated[StrictInt, Field(ge=0, le=500)]]


class RoboflowSnapshot(InputModel):
    model_config = ConfigDict(
        extra="forbid", revalidate_instances="always", str_strip_whitespace=False
    )

    kind: Literal["roboflow"]
    workspace: str = Field(
        pattern=r"^[A-Za-z0-9]+(?:[A-Za-z0-9_-]*[A-Za-z0-9])?$", max_length=100
    )
    project: str = Field(
        pattern=r"^[A-Za-z0-9]+(?:[A-Za-z0-9_-]*[A-Za-z0-9])?$", max_length=100
    )
    version: Annotated[StrictInt, Field(ge=1, le=999_999_999)]
    format: RoboflowFormat
    observed_at: AwareDatetime
    metadata: RoboflowMetadata
    package: RoboflowPackage | None = None

    @property
    def revision(self) -> str:
        return f"rf-version-{self.version}"

    @property
    def filename(self) -> str:
        return f"{self.project}-v{self.version}-{self.format}.zip"

    def matches(
        self, target: RoboflowTarget, revision: str, representation: str
    ) -> bool:
        return (
            (self.workspace, self.project, self.format)
            == (target.workspace, target.project, target.export_format)
            and (self.revision, self.format) == (revision, representation)
            and (self.package is None or self.package.filename == self.filename)
        )


class RoboflowExportState(InputModel):
    phase: Literal["waiting", "downloading"]
    deadline: AwareDatetime
    api_requests: Annotated[StrictInt, Field(ge=0, le=24)] = 0
    downloads: Annotated[StrictInt, Field(ge=0, le=2)] = 0
    retry_not_before: AwareDatetime | None = None
    progress: Annotated[float, Field(strict=True, ge=0, le=1)] | None = None


Snapshot = HttpSnapshot | RoboflowSnapshot
SnapshotStatus = Literal["not_saved", "pending", "available", "invalid"]


class DiscoveredVersion(TargetInput):
    model_config = ConfigDict(revalidate_instances="always")

    revision: str = Field(min_length=1, max_length=200)
    representation: str = Field(default="original", min_length=1, max_length=80)
    upstream_updated_at: AwareDatetime | None = None
    snapshot: Snapshot | None = None

    @field_validator("revision", "representation")
    @classmethod
    def safe_identifier(cls, value: str) -> str:
        if not re.fullmatch(r"[A-Za-z0-9._:/-]+", value) or any(
            part in ("", ".", "..") for part in value.split("/")
        ):
            raise ValueError("上游版本与表示必须是安全标识，不能包含网址。")
        return value

    @field_validator("representation")
    @classmethod
    def representation_has_no_path(cls, value: str) -> str:
        if "/" in value:
            raise ValueError("获取表示不能包含路径。")
        return value

    @model_validator(mode="after")
    def snapshot_matches_revision(self) -> "DiscoveredVersion":
        if isinstance(self.snapshot, RoboflowSnapshot):
            if (
                self.revision != self.snapshot.revision
                or self.representation != self.snapshot.format
                or self.snapshot.package is not None
            ):
                raise ValueError("Roboflow 观察须对应固定版本和格式，且尚无原包。")
        elif isinstance(self.snapshot, HttpSnapshot) and (
            self.revision != f"sha256-{self.snapshot.content_sha256}"
            or self.representation != "original"
        ):
            raise ValueError("响应快照必须对应其内容摘要版本及原始表示。")
        return self


class CheckResult(TargetInput):
    model_config = ConfigDict(revalidate_instances="always", str_strip_whitespace=False)

    versions: list[DiscoveredVersion] = Field(default_factory=list, max_length=100)
    checkpoint: str | None = Field(default=None, min_length=1, max_length=2000)

    @model_validator(mode="after")
    def unique_versions(self) -> "CheckResult":
        targets = {
            (version.revision, version.representation) for version in self.versions
        }
        if len(targets) != len(self.versions):
            raise ValueError("同一次检查不能重复声明同一版本与表示。")
        return self


class ObservationRead(_ReadModel):
    id: UUID
    check_id: UUID
    acquisition_task_id: UUID
    revision: str
    representation: str
    upstream_updated_at: datetime | None
    observed_at: datetime
    snapshot: Snapshot | None = None
    snapshot_status: SnapshotStatus = "not_saved"


class AcquisitionTaskRead(_ReadModel):
    id: UUID
    subscription_id: UUID
    target: SubscriptionTarget
    revision: str
    representation: str
    upstream_updated_at: datetime | None
    status: Literal["discovered"]
    created_at: datetime
    snapshot: Snapshot | None = None
    snapshot_status: SnapshotStatus = "not_saved"


class AcquisitionAttemptRead(_ReadModel):
    id: UUID
    task_id: UUID
    number: int
    status: CheckStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_code: str | None
    error_message: str | None
    asset_version_id: UUID | None
    roboflow_export_state: RoboflowExportState | None = None
    scheduler_run_id: UUID | None = None


class AcquisitionRead(_ReadModel):
    task: AcquisitionTaskRead
    status: AcquisitionStatus
    attempts: list[AcquisitionAttemptRead]


class AcquisitionSummary(_ReadModel):
    id: UUID
    subscription_id: UUID
    subscription_name: str
    target_kind: Literal["official_http", "huggingface", "roboflow"]
    revision: str
    representation: str
    created_at: datetime
    status: AcquisitionStatus
    attempt_number: int


class SubscriptionCheckRead(_ReadModel):
    id: UUID
    subscription_id: UUID
    checkpoint_revision: int
    created_at: datetime
    status: CheckStatus
    outcome: Literal["changed", "unchanged"] | None
    attempts: list[CheckAttemptRead]
    observations: list[ObservationRead]
