from fastapi.testclient import TestClient

from services.ingestion.app import app

client = TestClient(app)


def test_entity_path_endpoint_exists():
    response = client.get(
        "/entities/877b683c-4872-45cf-89c1-80aad1904e7f/path"
    )

    assert response.status_code == 200