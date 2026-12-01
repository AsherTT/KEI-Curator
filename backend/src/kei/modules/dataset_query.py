"""Resolve and deliver original members from fixed COCO publications."""

import hashlib
import json
import zipfile
from collections import defaultdict
from collections.abc import Callable
from dataclasses import dataclass
from pathlib import Path
from uuid import NAMESPACE_URL, UUID, uuid5

from sqlalchemy.orm import Session

from kei.contracts.dataset_query import (
    DatasetAnnotation,
    DatasetCategory,
    DatasetDelivery,
    DatasetFilter,
    DatasetManifest,
    DatasetMember,
    DatasetQuality,
    DatasetQuery,
    DatasetResult,
    PublishedDataset,
)
from kei.modules.knowledge import (
    DeliveryFailure,
    Knowledge,
    KnowledgeError,
    PublishedData,
    published_data,
)
from kei.modules.releases import digest

UNAVAILABLE = "此数据集的版本、许可或内容当前不可用。"
CONTENT_FAILURE = (
    *DeliveryFailure,
    OSError,
    ValueError,
    KeyError,
    TypeError,
    AttributeError,
    RuntimeError,
    zipfile.BadZipFile,
)


@dataclass(frozen=True)
class Dataset:
    members: list[DatasetMember]
    quality: DatasetQuality
    categories: list[str]
    labels: dict[str, dict[int, str]]


def _records(session: Session, target: UUID | None = None) -> list[PublishedData]:
    return published_data(
        session,
        target=target,
        kind="image",
        media_types=(),
        processor="detection-package",
    )


def _read(path: Path, record: PublishedData) -> Dataset:
    release = record.release
    if release is None:
        raise ValueError(UNAVAILABLE)
    with zipfile.ZipFile(path) as archive:
        data = json.loads(archive.read("artifacts/detection-dataset.json"))
        quality = DatasetQuality.model_validate_json(
            archive.read("artifacts/annotation-quality.json")
        )
    if (
        data["schema_version"] != "m3-detection-dataset-1"
        or data["format"] != "coco"
        or data["source"]["sha256"] != record.version.content_sha256
        or data["source"]["bytes"] != record.version.byte_size
    ):
        raise ValueError(UNAVAILABLE)

    inventory = {
        item["path"]: item
        for item in data["package_inventory"]
        if not item["directory"]
    }
    categories: set[str] = set()
    labels_by_split: dict[str, dict[int, str]] = {}
    members: list[DatasetMember] = []
    for split in sorted(data["splits"], key=lambda entry: entry["name"]):
        name = split["name"]
        labels = {
            entry["raw"]["id"]: entry["raw"]["name"] for entry in split["categories"]
        }
        labels_by_split[name] = labels
        categories.update(labels.values())
        boxes: dict[int, list[DatasetAnnotation]] = defaultdict(list)
        for value in split["annotations"]:
            raw = value["raw"]
            category = raw["category_id"]
            if category not in labels:
                raise ValueError(UNAVAILABLE)
            boxes[raw["image_id"]].append(
                DatasetAnnotation(
                    id=raw["id"],
                    category_id=category,
                    bbox=raw["bbox"],
                    source=value["source"],
                )
            )
        for image in split["images"]:
            raw = image["raw"]
            image_id = raw["id"]
            image_path = image["path"]
            member = inventory[image_path]
            decoded = image["decoded"]
            if member["sha256"] != decoded["byte_sha256"]:
                raise ValueError(UNAVAILABLE)
            members.append(
                DatasetMember(
                    id=uuid5(NAMESPACE_URL, f"{release.id}/{name}/{image_id}"),
                    image_id=image_id,
                    split=name,
                    path=image_path,
                    width=decoded["width"],
                    height=decoded["height"],
                    byte_size=member["bytes"],
                    content_sha256=member["sha256"],
                    annotations=boxes.pop(image_id, []),
                    source=image["source"],
                )
            )
        if boxes:
            raise ValueError(UNAVAILABLE)
    return Dataset(members, quality, sorted(categories), labels_by_split)


def _summary(record: PublishedData, data: Dataset) -> PublishedDataset:
    release = record.release
    license_name = record.source.license_name
    if release is None or not license_name or not license_name.strip():
        raise KnowledgeError(409, UNAVAILABLE)
    return PublishedDataset(
        id=release.id,
        asset_id=record.asset.id,
        title=record.asset.name,
        version_id=record.version.id,
        version_number=record.version.number,
        review_id=release.review_id,
        manifest_sha256=release.manifest_sha256,
        published_at=record.published_at,
        source_id=record.source.id,
        source_name=record.source.name,
        license_name=license_name,
        usage_notes=record.source.usage_notes,
        quality=data.quality,
        categories=data.categories,
        splits={
            name: [DatasetCategory(id=key, name=label) for key, label in labels.items()]
            for name, labels in data.labels.items()
        },
    )


class DatasetQueries:
    def __init__(self, knowledge: Knowledge) -> None:
        self.knowledge = knowledge
        self.sessions = knowledge.sessions

    def _current(self, target: UUID, manifest: str | None = None) -> PublishedData:
        with self.sessions() as session:
            records = _records(session, target)
        if not records or (
            manifest is not None and records[0].input_sha256 != manifest
        ):
            raise KnowledgeError(409, UNAVAILABLE)
        return records[0]

    def _open(self, record: PublishedData) -> Dataset:
        try:
            path = self.knowledge.verify_delivery(record, UNAVAILABLE)
            dataset = _read(path, record)
        except CONTENT_FAILURE as exc:
            raise KnowledgeError(409, UNAVAILABLE) from exc
        return dataset

    def list(
        self, *, checkpoint: Callable[[], None] | None = None
    ) -> list[PublishedDataset]:
        with self.sessions() as session:
            records = _records(session)
        latest: dict[UUID, PublishedDataset] = {}
        for record in sorted(
            records,
            key=lambda item: (item.version.number, item.published_at, item.target),
            reverse=True,
        ):
            if checkpoint:
                checkpoint()
            if record.asset.id not in latest:
                try:
                    dataset = self._open(record)
                    latest[record.asset.id] = _summary(
                        self._current(record.target, record.input_sha256), dataset
                    )
                except KnowledgeError:
                    continue
        return sorted(
            latest.values(), key=lambda item: (item.title.casefold(), item.id)
        )

    def _selection(
        self, target: UUID, scope: DatasetFilter, expected: str | None
    ) -> DatasetManifest:
        record = self._current(target)
        dataset = self._open(record)
        members = [
            member
            for member in dataset.members
            if (scope.split is None or member.split == scope.split)
            and (
                scope.category is None
                or any(
                    dataset.labels[member.split][item.category_id] == scope.category
                    for item in member.annotations
                )
            )
        ]
        summary = _summary(self._current(target, record.input_sha256), dataset)
        result_sha256 = digest(
            {
                "release_id": str(target),
                "manifest_sha256": summary.manifest_sha256,
                "scope": scope.model_dump(mode="json"),
                "members": [str(member.id) for member in members],
            }
        )
        if expected is not None and expected != result_sha256:
            raise KnowledgeError(409, "固定筛选摘要不匹配，请重新核对发布版本和条件。")
        return DatasetManifest(
            dataset=summary,
            scope=scope,
            members=members,
            total=len(members),
            result_sha256=result_sha256,
        )

    def query(self, target: UUID, query: DatasetQuery) -> DatasetResult:
        scope = DatasetFilter(category=query.category, split=query.split)
        selected = self._selection(target, scope, query.expected_sha256)
        return DatasetResult(
            dataset=selected.dataset,
            scope=scope,
            total=selected.total,
            result_sha256=selected.result_sha256,
            offset=query.offset,
            limit=query.limit,
            members=selected.members[query.offset : query.offset + query.limit],
        )

    def delivery(self, target: UUID, query: DatasetDelivery) -> DatasetManifest:
        scope = DatasetFilter(category=query.category, split=query.split)
        return self._selection(target, scope, query.expected_sha256)

    def media(self, target: UUID, member_id: UUID) -> tuple[bytes, str, str]:
        record = self._current(target)
        dataset = self._open(record)
        selected = next(
            (member for member in dataset.members if member.id == member_id), None
        )
        if selected is None:
            raise KnowledgeError(404, "当前发布不含此图片成员。")
        try:
            source = self.knowledge.catalog.blobs.verify(
                record.version.content_sha256, record.version.byte_size
            )
            with zipfile.ZipFile(source) as archive:
                info = archive.getinfo(selected.path)
                if info.file_size != selected.byte_size or info.is_dir():
                    raise ValueError(UNAVAILABLE)
                with archive.open(info) as stream:
                    body = stream.read(selected.byte_size + 1)
            if (
                len(body) != selected.byte_size
                or hashlib.sha256(body).hexdigest() != selected.content_sha256
            ):
                raise ValueError(UNAVAILABLE)
            if body.startswith(b"\x89PNG\r\n\x1a\n"):
                media_type = "image/png"
            elif body.startswith(b"\xff\xd8"):
                media_type = "image/jpeg"
            else:
                raise ValueError(UNAVAILABLE)
        except CONTENT_FAILURE as exc:
            raise KnowledgeError(409, UNAVAILABLE) from exc
        self._current(target, record.input_sha256)
        return body, media_type, selected.content_sha256
