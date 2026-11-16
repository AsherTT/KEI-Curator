"""应用装配入口。"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.api.catalog import router as catalog_router
from kei.api.health import router as health_router
from kei.api.local_access import LOCAL_RESPONSE_HEADERS, LocalAccessMiddleware
from kei.api.processing import router as processing_router
from kei.api.releases import router as releases_router
from kei.api.subscriptions import router as subscriptions_router
from kei.modules.catalog import Catalog, CatalogError
from kei.modules.processing import Processing, ProcessingError
from kei.modules.releases import ReleaseError, Releases
from kei.modules.subscriptions import SubscriptionError, Subscriptions
from kei.settings import Settings


def create_app(settings: Settings | None = None) -> FastAPI:
    settings = settings or Settings.from_env()
    engine = create_engine(
        settings.database_url,
        pool_pre_ping=True,
        hide_parameters=True,
        connect_args={"connect_timeout": 3},
    )

    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        try:
            yield
        finally:
            engine.dispose()

    app = FastAPI(
        title="KEI-Curator 数据中台",
        version="0.1.0",
        description="本地数据资产登记、导入、基础检查及版本发布。暂不支持公网部署和多租户。",
        lifespan=lifespan,
    )
    app.add_middleware(LocalAccessMiddleware)
    app.state.catalog = Catalog(
        sessionmaker(engine, expire_on_commit=False),
        BlobStore(settings.storage_root),
        settings.max_upload_bytes,
    )
    app.state.processing = Processing(
        engine, app.state.catalog.blobs, settings.max_upload_bytes
    )
    app.state.releases = Releases(
        sessionmaker(engine, expire_on_commit=False), app.state.catalog.blobs
    )
    app.state.subscriptions = Subscriptions(engine)

    @app.exception_handler(SubscriptionError)
    async def subscription_error(
        request: Request, error: SubscriptionError
    ) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(CatalogError)
    async def catalog_error(request: Request, error: CatalogError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(BlobIntegrityError)
    async def blob_error(request: Request, error: BlobIntegrityError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": str(error)})

    @app.exception_handler(ProcessingError)
    async def processing_error(
        request: Request, error: ProcessingError
    ) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(OperationalError)
    async def database_error(request: Request, error: OperationalError) -> JSONResponse:
        return JSONResponse(status_code=503, content={"detail": "数据库暂不可用。"})

    @app.exception_handler(ReleaseError)
    async def release_error(request: Request, error: ReleaseError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(Exception)
    async def unexpected_error(request: Request, error: Exception) -> PlainTextResponse:
        return PlainTextResponse(
            "Internal Server Error", status_code=500, headers=LOCAL_RESPONSE_HEADERS
        )

    app.include_router(health_router, prefix="/api/v1")
    app.include_router(catalog_router, prefix="/api/v1")
    app.include_router(processing_router, prefix="/api/v1")
    app.include_router(releases_router, prefix="/api/v1")
    app.include_router(subscriptions_router, prefix="/api/v1")
    return app
