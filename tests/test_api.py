"""Базовые тесты API."""
from fastapi.testclient import TestClient

from qc_api.main import app

client = TestClient(app)


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_results_empty():
    resp = client.get("/results")
    assert resp.status_code == 200
    assert resp.json()["results"] == []