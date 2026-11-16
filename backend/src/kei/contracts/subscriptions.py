"""订阅目标、可信检查结果与持久发现记录的显式契约。"""

import re
from datetime import UTC, datetime
from typing import Annotated, Any, Literal
from uuid import UUID

from pydantic import (
    AwareDatetime,
    BaseModel,
    ConfigDict,
    Field,
    field_validator,
    model_validator,
)

from kei.contracts.catalog import InputModel

CheckStatus = Literal["queued", "running", "succeeded", "failed", "interrupted"]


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


SubscriptionTarget = Annotated[
    OfficialTarget | HuggingFaceTarget | RoboflowTarget,
    Field(discriminator="kind"),
]


class SubscriptionCreate(InputModel):
    name: str = Field(min_length=1, max_length=200)
    source_id: UUID
    asset_id: UUID
    target: SubscriptionTarget
    schedule: Literal["manual", "daily"] = "manual"
    timezone: Literal["Asia/Shanghai"] = "Asia/Shanghai"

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
    connector_status: Literal["not_connected"] = "not_connected"


class CheckAttemptRead(_ReadModel):
    id: UUID
    number: int
    status: CheckStatus
    created_at: datetime
    started_at: datetime | None
    finished_at: datetime | None
    error_code: str | None
    error_message: str | None


class DiscoveredVersion(TargetInput):
    model_config = ConfigDict(revalidate_instances="always")

    revision: str = Field(min_length=1, max_length=200)
    representation: str = Field(default="original", min_length=1, max_length=80)
    upstream_updated_at: AwareDatetime | None = None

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


class AcquisitionTaskRead(_ReadModel):
    id: UUID
    subscription_id: UUID
    target: SubscriptionTarget
    revision: str
    representation: str
    upstream_updated_at: datetime | None
    status: Literal["discovered"]
    created_at: datetime


class SubscriptionCheckRead(_ReadModel):
    id: UUID
    subscription_id: UUID
    checkpoint_revision: int
    created_at: datetime
    status: CheckStatus
    outcome: Literal["changed", "unchanged"] | None
    attempts: list[CheckAttemptRead]
    observations: list[ObservationRead]
