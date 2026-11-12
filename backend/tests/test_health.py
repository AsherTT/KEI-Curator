from fastapi.testclient import TestClient

from kei.bootstrap import create_app


def test_health_returns_process_status() -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json() == {"status": "ok", "service": "kei-curator"}


def test_openapi_describes_health_response_and_operation() -> None:
    with TestClient(
        create_app(), base_url="http://127.0.0.1", client=("127.0.0.1", 50000)
    ) as client:
        schema_response = client.get("/openapi.json")
        health_response = client.get("/api/v1/health")

    assert schema_response.status_code == 200
    document = schema_response.json()
    operation = document["paths"]["/api/v1/health"]["get"]
    assert operation["operationId"] == "get_health"
    response_schema = operation["responses"]["200"]["content"]["application/json"][
        "schema"
    ]
    assert response_schema["$ref"] == "#/components/schemas/HealthStatus"

    health_schema = document["components"]["schemas"]["HealthStatus"]
    assert health_schema["type"] == "object"
    properties = health_schema["properties"]
    assert set(properties) == {"status", "service"}
    assert all(field["type"] == "string" for field in properties.values())
    documented_response = {name: field["const"] for name, field in properties.items()}
    assert documented_response == health_response.json()
