from uuid import uuid4

from fastapi.testclient import TestClient
from test_catalog import prepare, upload


def test_publication_history_survives_withdrawal_and_revocation(
    client: TestClient,
) -> None:
    source, asset = prepare(client)
    version = upload(client, asset, b"provenance").json()["id"]
    endpoint = f"/api/v1/versions/{version}/publication-history"
    assert client.get(endpoint).json() == []
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    assert client.post(f"/api/v1/versions/{version}/publish").status_code == 200
    reason = "原始数字存在误录，保留历史供核查"
    assert (
        client.post(
            f"/api/v1/versions/{version}/withdraw", json={"reason": reason}
        ).status_code
        == 200
    )
    first = client.get(endpoint).json()
    assert [row["action"] for row in first] == ["published", "withdrawn"]
    assert all(row["version_id"] == version for row in first)
    assert all(row["license_name"] == "CC0-1.0" for row in first)
    assert all(row["created_at"] for row in first)
    assert first[0]["reason"] is None
    assert first[1]["reason"] == reason
    # 重复撤回保留首次原因；许可变化只影响交付，不删除审计记录。
    assert (
        client.post(
            f"/api/v1/versions/{version}/withdraw", json={"reason": "再次请求"}
        ).status_code
        == 200
    )
    assert (
        client.patch(
            f"/api/v1/sources/{source}/approval", json={"approved_for_use": False}
        ).status_code
        == 200
    )
    assert client.get(endpoint).json() == first
    assert client.get(f"/api/v1/versions/{version}/download").status_code == 409
    assert (
        client.get(f"/api/v1/versions/{uuid4()}/publication-history").status_code == 404
    )
