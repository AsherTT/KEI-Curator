"""应用装配入口。"""

from fastapi import FastAPI

from kei.api.health import router as health_router


def create_app() -> FastAPI:
    app = FastAPI(
        title="KEI-Curator 数据中台",
        version="0.1.0",
        description="当前为后端运行底座，数据和 Agent 能力尚未接入。",
    )
    app.include_router(health_router, prefix="/api/v1")
    return app
