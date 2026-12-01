"""M6.1 evidence delegates to published M5 data and preserves its scope."""

from uuid import UUID

from test_catalog import prepare
from test_dataset_query import _attempt
from test_knowledge import asset, rebuild, source, version
from test_releases import publish
from test_table_query import _csv

from kei.contracts.curator import (
    DataNeed,
    DatasetEvidence,
    DocumentEvidence,
    TableEvidence,
)
from kei.contracts.table_query import TableFilter
from kei.modules.curator import CuratorEvidence


def resolver(client):
    state = client.app.state
    return CuratorEvidence(state.knowledge, state.table_queries, state.dataset_queries)


def test_fixed_month_and_asset_row_filter_match_m5_and_lose_released_access(client):
    source_id, table_id = prepare(client, kind="table")
    fixed = _csv(
        client,
        table_id,
        "scope",
        "园区,期间,用量(kWh)\n松湾,2026-08,\n北岸,2026-08,25\n松湾,2026-09,30\n",
    )
    service = resolver(client)
    need = DataNeed(
        kind="table",
        purpose="internal",
        target=UUID(fixed["id"]),
        month="2026-08",
        columns=["用量(kWh)"],
        filters=[TableFilter(column="A", operator="equals", value="松湾")],
    )
    output = service.resolve(need)
    assert output.status == "partial"
    (evidence,) = output.evidence
    assert isinstance(evidence, TableEvidence) and evidence.missing_rows == [2]
    direct = client.post(
        f"/api/v1/knowledge/tables/{fixed['id']}/query",
        json=evidence.result.scope.model_dump(mode="json"),
    )
    assert direct.status_code == 200
    assert direct.json() == evidence.result.model_dump(mode="json")
    assert service.revalidate(output) == output
    assert service.resolve(need.model_copy(update={"month": "2026-10"})).status == (
        "no_results"
    )
    assert (
        client.patch(
            f"/api/v1/sources/{source_id}/approval", json={"approved_for_use": False}
        ).status_code
        == 200
    )
    unavailable = service.resolve(need)
    assert unavailable.status == "no_results" and not unavailable.evidence
    reopened = service.revalidate(output)
    assert reopened.status == "no_results" and not reopened.evidence


def test_document_resolution_retains_citation_and_holds_external_delivery(client):
    source_id = source(client)
    asset_id = asset(client, source_id, "巡检记录")
    fixed = version(client, asset_id, "热成像检查逆变器 INV-204。", "inv-204")
    assert client.post(f"/api/v1/versions/{fixed['id']}/publish").status_code == 200
    rebuild(client)
    service = resolver(client)
    need = DataNeed(kind="document", query="INV-204", purpose="internal")
    result = service.resolve(need)
    assert result.status == "satisfied"
    (evidence,) = result.evidence
    assert isinstance(evidence, DocumentEvidence)
    direct = client.get(f"/api/v1/knowledge/citations/{evidence.citation.id}")
    assert direct.status_code == 200
    assert direct.json() == evidence.citation.model_dump(mode="json")
    assert service.resolve(DataNeed(query="INV-204")).missing == ["kind", "purpose"]
    restricted = service.resolve(need.model_copy(update={"purpose": "external"}))
    assert restricted.status == "needs_authorization" and not restricted.evidence


def test_coco_resolution_retains_m5_selection_and_published_scope(client, database):
    _, asset_id = prepare(client, kind="image")
    attempt, _ = _attempt(client, database, asset_id, "curator-coco")
    fixed = publish(client, attempt)
    need = DataNeed(
        kind="dataset",
        purpose="internal",
        target=UUID(fixed["id"]),
        category="组件热斑",
        split="train",
    )
    result = resolver(client).resolve(need)
    assert result.status == "satisfied"
    (evidence,) = result.evidence
    assert isinstance(evidence, DatasetEvidence)
    direct = client.post(
        f"/api/v1/knowledge/datasets/{fixed['id']}/query",
        json={"category": "组件热斑", "split": "train", "limit": 12},
    )
    assert direct.status_code == 200
    assert direct.json() == evidence.result.model_dump(mode="json")
