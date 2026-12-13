"""Тесты API."""
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

from qc_api.db.models import Base
from qc_api.db.session import get_session
from qc_api.main import app
from tests.fixtures.generate import add_spot, make_clean, to_bytes

client = TestClient(app)


def make_session():
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(engine)
    return sessionmaker(bind=engine)()


def test_health_ok():
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_analyze_and_get_results():
    session = make_session()
    app.dependency_overrides[get_session] = lambda: session
    try:
        img = to_bytes(add_spot(make_clean()))
        resp = client.post(
            "/analyze",
            data={"image_id": "img_test_1"},
            files={"file": ("t.png", img, "image/png")},
        )
        assert resp.status_code == 201
        body = resp.json()
        assert body["image_id"] == "img_test_1"
        assert body["verdict"] in {"ok", "defect", "review"}

        results = client.get("/results").json()["results"]
        assert len(results) == 1
        assert results[0]["image_id"] == "img_test_1"
    finally:
        app.dependency_overrides.clear()


def test_analyze_rejects_bad_type():
    session = make_session()
    app.dependency_overrides[get_session] = lambda: session
    try:
        resp = client.post(
            "/analyze",
            data={"image_id": "x"},
            files={"file": ("t.txt", b"hello", "text/plain")},
        )
        assert resp.status_code == 415
    finally:
        app.dependency_overrides.clear()

def test_analyze_rejects_too_large_file():
    """Файл больше лимита -> 413."""
    from qc_api.config import settings

    limit = settings.upload_max_mb * 1024 * 1024
    big = b"\x89PNG\r\n\x1a\n" + b"0" * (limit + 1024)

    session = make_session()
    app.dependency_overrides[get_session] = lambda: session
    try:
        resp = client.post(
            "/analyze",
            data={"image_id": "too_big"},
            files={"file": ("big.png", big, "image/png")},
        )
        assert resp.status_code == 413
    finally:
        app.dependency_overrides.clear()
