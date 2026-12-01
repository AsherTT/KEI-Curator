"""Local routes for fixed, published table queries and downloads."""

import hashlib
from typing import Annotated, Literal, cast
from uuid import UUID

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response

from kei.contracts.table_query import PublishedTable, TableQuery, TableResult
from kei.modules.table_query import TableQueries, csv_bytes

router = APIRouter(prefix="/knowledge/tables", tags=["结构化表格查询"])


def tables_for(request: Request) -> TableQueries:
    return cast(TableQueries, request.app.state.table_queries)


TablesDep = Annotated[TableQueries, Depends(tables_for)]


@router.get("", response_model=list[PublishedTable])
def list_tables(tables: TablesDep) -> list[PublishedTable]:
    return tables.list()


@router.post("/{target}/query", response_model=TableResult)
def query_table(target: UUID, query: TableQuery, tables: TablesDep) -> TableResult:
    return tables.query(target, query)


@router.post(
    "/{target}/download",
    response_class=Response,
    responses={
        200: {
            "content": {
                "text/csv": {"schema": {"type": "string"}},
                "application/json": {
                    "schema": {"$ref": "#/components/schemas/TableResult"}
                },
            },
            "headers": {"X-Content-SHA256": {"schema": {"type": "string"}}},
        }
    },
)
def download_table(
    target: UUID,
    query: TableQuery,
    tables: TablesDep,
    format: Literal["csv", "json"] = "csv",
) -> Response:
    result = tables.query(target, query)
    if format == "csv":
        body = csv_bytes(result)
        media_type = "text/csv"
    else:
        body = (result.model_dump_json(indent=2) + "\n").encode()
        media_type = "application/json"
    filename = f"kei-table-{target}-{result.result_sha256[:12]}.{format}"
    return Response(
        body,
        media_type=media_type,
        headers={
            "Content-Disposition": f'attachment; filename="{filename}"',
            "X-Content-SHA256": hashlib.sha256(body).hexdigest(),
        },
    )
