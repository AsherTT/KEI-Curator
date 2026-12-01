"""HF 订阅的 connector_status 必须反映真实接入状态，而不是恒为 not_connected。"""

from fastapi.testclient import TestClient
from sqlalchemy.orm import Session

from kei.adapters.database import Asset


def _hf_source_asset(
    client: TestClient, *, origin: str = "https://huggingface.co"
) -> tuple[str, str]:
    source = client.post(
        "/api/v1/sources",
        json={
            "name": "HF 来源",
            "origin_url": origin,
            "license_name": "CC0-1.0",
            "approved_for_use": True,
        },
    )
    assert source.status_code == 201, source.text
    asset = client.post(
        "/api/v1/assets",
        json={"name": "HF 表", "source_id": source.json()["id"], "kind": "table"},
    )
    assert asset.status_code == 201, asset.text
    return source.json()["id"], asset.json()["id"]


def _subscribe(
    client: TestClient, source_id: str, asset_id: str, key: str, **target_overrides
):
    target = {
        "kind": "huggingface",
        "repo_id": "owner/dataset",
        "path": "prompts.csv",
        "revision": "main",
    }
    target.update(target_overrides)
    return client.post(
        "/api/v1/subscriptions",
        json={
            "name": key,
            "source_id": source_id,
            "asset_id": asset_id,
            "target": target,
        },
        headers={"Idempotency-Key": key},
    )


def test_hf_subscription_reports_ready_when_configured(client: TestClient) -> None:
    source_id, asset_id = _hf_source_asset(client)
    created = _subscribe(client, source_id, asset_id, "hf-ready")
    assert created.status_code == 201, created.text
    body = created.json()
    # 配置自洽即为 ready；这不代表上游健康，只表示可以发起检查。
    assert body["connector_status"] == "ready", body
    read = client.get(f"/api/v1/subscriptions/{body['id']}")
    assert read.json()["connector_status"] == "ready"


def test_hf_ready_tolerates_trailing_slash_origin(client: TestClient) -> None:
    source_id, asset_id = _hf_source_asset(client, origin="https://huggingface.co/")
    created = _subscribe(client, source_id, asset_id, "hf-slash")
    assert created.status_code == 201, created.text
    assert created.json()["connector_status"] == "ready"


def test_hf_subscription_not_ready_for_foreign_origin(client: TestClient) -> None:
    source_id, asset_id = _hf_source_asset(client, origin="https://example.com")
    created = _subscribe(client, source_id, asset_id, "hf-foreign")
    assert created.status_code == 201, created.text
    assert created.json()["connector_status"] == "not_connected"


def test_hf_subscription_not_ready_on_asset_kind_mismatch(
    client: TestClient, database
) -> None:
    source_id, asset_id = _hf_source_asset(client)
    # 把资产改成 text，与 .csv（table）不相容。
    with Session(database) as session, session.begin():
        asset = session.get(Asset, __import__("uuid").UUID(asset_id))
        assert asset is not None
        asset.kind = "text"
    created = _subscribe(client, source_id, asset_id, "hf-kind")
    assert created.status_code == 201, created.text
    assert created.json()["connector_status"] == "not_connected"


def test_official_subscription_unaffected(client: TestClient) -> None:
    # 回归：官方源路径不经 HF 分支，行为保持原样。
    from test_official_acquisition import prepare_official

    _, _, subscription = prepare_official(client)
    assert subscription["connector_status"] == "ready"
