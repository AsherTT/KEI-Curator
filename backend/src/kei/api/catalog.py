from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Header, Query, Request
from fastapi.responses import FileResponse
from starlette.concurrency import run_in_threadpool

from kei.contracts.catalog import (
    AssetInput,
    AssetKind,
    AssetPage,
    AssetRead,
    CatalogStatus,
    ImportMetadata,
    PublicationEventRead,
    SourceApproval,
    SourceInput,
    SourceRead,
    VersionRead,
    Withdrawal,
)
from kei.modules.catalog import Catalog, CatalogError

router = APIRouter(tags=["数据资产"])


def catalog_for(request: Request) -> Catalog:
    return cast(Catalog, request.app.state.catalog)


CatalogDep = Annotated[Catalog, Depends(catalog_for)]
PageLimit = Annotated[int, Query(ge=1, le=100)]
PageOffset = Annotated[int, Query(ge=0)]


@router.post("/sources", response_model=SourceRead, status_code=201)
def create_source(data: SourceInput, catalog: CatalogDep) -> SourceRead:
    return catalog.create_source(data)


@router.get("/sources", response_model=list[SourceRead])
def list_sources(
    catalog: CatalogDep, limit: PageLimit = 50, offset: PageOffset = 0
) -> list[SourceRead]:
    return catalog.list_sources(limit, offset)


@router.patch("/sources/{source_id}/approval", response_model=SourceRead)
def approve_source(
    source_id: UUID, data: SourceApproval, catalog: CatalogDep
) -> SourceRead:
    return catalog.approve_source(source_id, data)


@router.post("/assets", response_model=AssetRead, status_code=201)
def create_asset(data: AssetInput, catalog: CatalogDep) -> AssetRead:
    return catalog.create_asset(data)


@router.get("/assets", response_model=list[AssetRead])
def list_assets(
    catalog: CatalogDep, limit: PageLimit = 50, offset: PageOffset = 0
) -> list[AssetRead]:
    return catalog.list_assets(limit, offset)


@router.get("/catalog/assets", response_model=AssetPage)
def asset_catalog(
    catalog: CatalogDep,
    q: Annotated[str | None, Query(max_length=200)] = None,
    kind: AssetKind | None = None,
    status: CatalogStatus | None = None,
    limit: PageLimit = 24,
    offset: PageOffset = 0,
    asset_id: UUID | None = None,
    source_id: UUID | None = None,
) -> AssetPage:
    return catalog.asset_catalog(
        q, kind, status, limit, offset, asset_id=asset_id, source_id=source_id
    )


@router.get("/assets/{asset_id}", response_model=AssetRead)
def get_asset(asset_id: UUID, catalog: CatalogDep) -> AssetRead:
    return catalog.get_asset(asset_id)


@router.post(
    "/assets/{asset_id}/versions",
    response_model=VersionRead,
    status_code=201,
    summary="导入原始文件并执行基础检查",
    openapi_extra={
        "requestBody": {
            "required": True,
            "content": {
                "application/octet-stream": {
                    "schema": {"type": "string", "format": "binary"}
                }
            },
        }
    },
)
async def import_version(
    asset_id: UUID,
    request: Request,
    metadata: Annotated[ImportMetadata, Query()],
    idempotency_key: Annotated[
        str, Header(min_length=1, max_length=128, pattern=r"^[A-Za-z0-9._:-]+$")
    ],
    catalog: CatalogDep,
) -> VersionRead:
    content_type = request.headers.get("content-type", "").split(";", 1)[0].lower()
    if content_type != "application/octet-stream":
        raise CatalogError(415, "请以 application/octet-stream 上传原件。")
    content = bytearray()
    async for chunk in request.stream():
        if len(content) + len(chunk) > catalog.max_upload_bytes:
            raise CatalogError(413, "文件超过上传大小限制。")
        content.extend(chunk)
    return await run_in_threadpool(
        catalog.import_version, asset_id, bytes(content), idempotency_key, metadata
    )


@router.get("/assets/{asset_id}/versions", response_model=list[VersionRead])
def list_versions(
    asset_id: UUID, catalog: CatalogDep, limit: PageLimit = 50, offset: PageOffset = 0
) -> list[VersionRead]:
    return catalog.list_versions(asset_id, limit, offset)


@router.get("/assets/{asset_id}/published", response_model=VersionRead)
def latest_published(asset_id: UUID, catalog: CatalogDep) -> VersionRead:
    return catalog.latest_published(asset_id)


@router.get("/versions/{version_id}", response_model=VersionRead)
def get_version(version_id: UUID, catalog: CatalogDep) -> VersionRead:
    return catalog.get_version(version_id)


@router.post("/versions/{version_id}/publish", response_model=VersionRead)
def publish(version_id: UUID, catalog: CatalogDep) -> VersionRead:
    return catalog.publish(version_id)


@router.get(
    "/versions/{version_id}/publication-history",
    response_model=list[PublicationEventRead],
)
def publication_history(
    version_id: UUID, catalog: CatalogDep
) -> list[PublicationEventRead]:
    return catalog.publication_history(version_id)


@router.post("/versions/{version_id}/withdraw", response_model=VersionRead)
def withdraw(version_id: UUID, data: Withdrawal, catalog: CatalogDep) -> VersionRead:
    return catalog.withdraw(version_id, data.reason)


@router.get("/versions/{version_id}/download", response_class=FileResponse)
def download(version_id: UUID, catalog: CatalogDep) -> FileResponse:
    path, version = catalog.download(version_id)
    return FileResponse(
        path,
        media_type=version.media_type,
        filename=version.original_filename,
        headers={
            "X-Content-SHA256": version.content_sha256,
            "X-Content-Type-Options": "nosniff",
        },
    )
