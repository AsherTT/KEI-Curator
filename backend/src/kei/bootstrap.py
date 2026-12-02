"""应用装配入口。"""

from collections.abc import AsyncIterator
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exception_handlers import request_validation_exception_handler
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse, PlainTextResponse
from sqlalchemy import create_engine
from sqlalchemy.exc import OperationalError
from sqlalchemy.orm import sessionmaker

from kei.adapters.blobs import BlobIntegrityError, BlobStore
from kei.api.acquisition import router as acquisition_router
from kei.api.catalog import router as catalog_router
from kei.api.curator import router as curator_router
from kei.api.dataset_query import router as dataset_query_router
from kei.api.health import router as health_router
from kei.api.knowledge import router as knowledge_router
from kei.api.local_access import LOCAL_RESPONSE_HEADERS, LocalAccessMiddleware
from kei.api.processing import router as processing_router
from kei.api.releases import router as releases_router
from kei.api.subscriptions import router as subscriptions_router
from kei.api.table_query import router as table_query_router
from kei.modules.acquisition import OfficialAcquisitions
from kei.modules.catalog import Catalog, CatalogError
from kei.modules.curator import CuratorEvidence
from kei.modules.curator_access import CuratorAccess, CuratorError
from kei.modules.curator_acquisition import CuratorAcquisition
from kei.modules.curator_investigation import CuratorInvestigation
from kei.modules.curator_model import CuratorModel
from kei.modules.curator_tasks import CuratorTasks
from kei.modules.dataset_query import DatasetQueries
from kei.modules.knowledge import Knowledge, KnowledgeError
from kei.modules.processing import Processing, ProcessingError
from kei.modules.releases import ReleaseError, Releases
from kei.modules.subscriptions import SubscriptionError
from kei.modules.table_query import TableQueries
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
            await curator_tasks.close()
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
    app.state.knowledge = Knowledge(app.state.catalog, app.state.releases)
    app.state.table_queries = TableQueries(app.state.knowledge)
    app.state.dataset_queries = DatasetQueries(app.state.knowledge)
    acquisitions = OfficialAcquisitions(
        engine,
        app.state.catalog,
        hf_proxy=settings.hf_proxy,
        roboflow_key=settings.roboflow_api_key,
    )
    app.state.acquisitions = acquisitions
    app.state.subscriptions = acquisitions.subscriptions
    curator_model = (
        CuratorModel(
            settings.curator_model_url,
            settings.curator_model_name,
            settings.curator_model_api_key,
        )
        if settings.curator_model_url and settings.curator_model_name
        else None
    )
    curator_tasks = CuratorTasks(
        app.state.catalog.sessions,
        CuratorEvidence(
            app.state.knowledge, app.state.table_queries, app.state.dataset_queries
        ),
        curator_model.plan if curator_model else None,
        investigation=CuratorInvestigation(
            app.state.catalog.sessions,
            hf_proxy=settings.hf_proxy,
            roboflow_key=settings.roboflow_api_key,
        ),
        acquisition=CuratorAcquisition(acquisitions),
    )
    app.state.curator_tasks = curator_tasks
    app.state.curator_access = CuratorAccess(settings.curator_access_file)

    @app.exception_handler(SubscriptionError)
    async def subscription_error(
        request: Request, error: SubscriptionError
    ) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(RequestValidationError)
    async def validation_error(
        request: Request, error: RequestValidationError
    ) -> JSONResponse:
        if (
            request.method == "POST"
            and request.url.path.rstrip("/") == "/api/v1/subscriptions"
        ):
            target = error.body.get("target") if isinstance(error.body, dict) else None
            if isinstance(target, dict) and target.get("kind") == "roboflow":
                return JSONResponse(
                    status_code=422,
                    content={
                        "detail": [
                            {
                                "loc": ["body"],
                                "type": "value_error",
                                "msg": "Roboflow 订阅参数无效。",
                            }
                        ]
                    },
                )
        return await request_validation_exception_handler(request, error)

    @app.exception_handler(CatalogError)
    async def catalog_error(request: Request, error: CatalogError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(KnowledgeError)
    async def knowledge_error(request: Request, error: KnowledgeError) -> JSONResponse:
        return JSONResponse(status_code=error.status, content={"detail": error.detail})

    @app.exception_handler(CuratorError)
    async def curator_error(request: Request, error: CuratorError) -> JSONResponse:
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
    app.include_router(knowledge_router, prefix="/api/v1")
    app.include_router(table_query_router, prefix="/api/v1")
    app.include_router(dataset_query_router, prefix="/api/v1")
    app.include_router(curator_router, prefix="/api/v1")
    app.include_router(subscriptions_router, prefix="/api/v1")
    app.include_router(acquisition_router, prefix="/api/v1")
    return app
