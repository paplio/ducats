def test_health() -> None:
    from fastapi.testclient import TestClient

    from ducats.main import app

    with TestClient(app) as client:
        response = client.get("/health")
        assert response.status_code == 200
        assert response.json()["status"] == "ok"


def test_api_endpoints_shape() -> None:
    from fastapi.testclient import TestClient

    from ducats.main import app

    with TestClient(app) as client:
        assert client.get("/api/overview").status_code == 200
        assert client.get("/api/strategies").status_code == 200
        assert client.get("/api/trades").status_code == 200
        assert client.get("/api/orders").status_code == 200
        assert client.get("/api/lab").status_code == 200
        assert client.get("/api/lab/proposals").status_code == 200
        assert client.get("/api/settings").status_code == 200
        assert client.get("/api/market/instruments").status_code == 200
        assert client.get("/api/market/features/latest").status_code == 200
        strategies = client.get("/api/strategies").json()
        assert len(strategies) >= 2
