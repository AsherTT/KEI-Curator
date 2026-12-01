"""Authorized dataset discovery, selection and original member retrieval."""

import hashlib
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response

from kei.contracts.dataset_query import (
    DatasetDelivery,
    DatasetManifest,
    DatasetQuery,
    DatasetResult,
    PublishedDataset,
)
from kei.modules.dataset_query import DatasetQueries

router = APIRouter(prefix="/knowledge/datasets", tags=["图片与数据集"])


def datasets_for(request: Request) -> DatasetQueries:
    return cast(DatasetQueries, request.app.state.dataset_queries)


DatasetsDep = Annotated[DatasetQueries, Depends(datasets_for)]


@router.get("", response_model=list[PublishedDataset])
def list_datasets(datasets: DatasetsDep) -> list[PublishedDataset]:
    return datasets.list()


@router.post("/{target}/query", response_model=DatasetResult)
def query_dataset(
    target: UUID, query: DatasetQuery, datasets: DatasetsDep
) -> DatasetResult:
    return datasets.query(target, query)


@router.post(
    "/{target}/download",
    response_class=Response,
    responses={
        200: {
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/DatasetManifest"}
                }
            },
            "headers": {"X-Content-SHA256": {"schema": {"type": "string"}}},
        }
    },
    response_model=DatasetManifest,
)
def download_dataset(
    target: UUID, query: DatasetDelivery, datasets: DatasetsDep
) -> Response:
    result = datasets.delivery(target, query)
    body = (result.model_dump_json(indent=2) + "\n").encode()
    return Response(
        body,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="kei-dataset-{target}.json"',
            "X-Content-SHA256": hashlib.sha256(body).hexdigest(),
        },
    )


@router.get(
    "/{target}/members/{member_id}",
    response_class=Response,
    responses={
        200: {
            "content": {
                media: {"schema": {"type": "string", "format": "binary"}}
                for media in ("image/png", "image/jpeg")
            },
            "headers": {"X-Content-SHA256": {"schema": {"type": "string"}}},
        }
    },
)
def dataset_member(
    target: UUID, member_id: UUID, datasets: DatasetsDep, download: bool = False
) -> Response:
    body, media_type, checksum = datasets.media(target, member_id)
    headers = {"X-Content-SHA256": checksum}
    if download:
        suffix = "png" if media_type == "image/png" else "jpg"
        headers["Content-Disposition"] = (
            f'attachment; filename="kei-image-{member_id}.{suffix}"'
        )
    return Response(body, media_type=media_type, headers=headers)
