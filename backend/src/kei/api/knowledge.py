"""Routes for local document search and fixed citation delivery."""

import hashlib
from typing import Annotated, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Query, Request
from fastapi.responses import Response

from kei.contracts.knowledge import CitationRead, DocumentSearch, IndexBuild
from kei.modules.knowledge import Knowledge

router = APIRouter(prefix="/knowledge", tags=["文档检索与引用"])


def knowledge_for(request: Request) -> Knowledge:
    return cast(Knowledge, request.app.state.knowledge)


KnowledgeDep = Annotated[Knowledge, Depends(knowledge_for)]


@router.post("/index/rebuild", response_model=IndexBuild)
def rebuild_index(knowledge: KnowledgeDep) -> IndexBuild:
    return knowledge.rebuild()


@router.get("/documents", response_model=DocumentSearch)
def search_documents(
    knowledge: KnowledgeDep,
    q: Annotated[str, Query(min_length=1, max_length=80)],
    limit: Annotated[int, Query(ge=1, le=50)] = 25,
) -> DocumentSearch:
    return knowledge.search(q, limit)


@router.get("/citations/{citation_id}", response_model=CitationRead)
def citation(citation_id: UUID, knowledge: KnowledgeDep) -> CitationRead:
    return knowledge.citation(citation_id)


@router.get(
    "/citations/{citation_id}/download",
    response_class=Response,
    responses={
        200: {
            "content": {
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/CitationRead"}
                }
            },
            "headers": {"X-Content-SHA256": {"schema": {"type": "string"}}},
        }
    },
)
def download_citation(citation_id: UUID, knowledge: KnowledgeDep) -> Response:
    contents = (
        knowledge.citation(citation_id).model_dump_json(indent=2) + "\n"
    ).encode()
    filename = f"kei-citation-{citation_id}.json"
    return Response(
        contents,
        media_type="application/json",
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-SHA256": hashlib.sha256(contents).hexdigest(),
        },
    )
