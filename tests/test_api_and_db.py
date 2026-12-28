"""End-to-end tests for FastAPI REST endpoints and SQLAlchemy persistence."""

from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from backend.main import app
from database.connection import Base, get_db
from tests.test_dataset_and_ml import _valid_startup_input


def _make_test_client(tmp_db_path: str) -> TestClient:
    engine = create_engine(f"sqlite:///{tmp_db_path}", connect_args={"check_same_thread": False})
    import database.models  # noqa: F401

    Base.metadata.create_all(bind=engine)
    TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

    def override_get_db():
        db = TestingSessionLocal()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    return TestClient(app)


def test_full_api_workflow_history_and_pdf(tmp_path):
    client = _make_test_client(str(tmp_path / "test_app.db"))
    try:
        health = client.get("/health")
        assert health.status_code == 200
        assert health.json()["ml_model_ready"] is True

        ml_eval = client.get("/ml/evaluation")
        assert ml_eval.status_code == 200
        assert ml_eval.json()["evaluation"]["best_model_name"] == "XGBoost"

        payload = _valid_startup_input()
        analyze = client.post("/analyze-startup", json=payload)
        assert analyze.status_code == 200
        body = analyze.json()
        aid = body["analysis_id"]
        assert aid is not None
        assert body["database_persisted"] is True
        assert body["prediction"]["model_status"] == "ready"

        # Individual module endpoints
        assert client.post("/predict-success", json=payload).status_code == 200
        assert client.post("/validate-market", json=payload).status_code == 200
        assert client.post("/analyze-financials", json=payload).status_code == 200
        assert client.post("/analyze-risks", json=payload).status_code == 200
        assert client.post("/analyze-competitors", json=payload).status_code == 200
        assert client.post("/generate-recommendations", json=payload).status_code == 200

        # History & PDF retrieval
        hist = client.get("/analysis-history")
        assert hist.status_code == 200
        assert len(hist.json()) == 1
        assert hist.json()[0]["analysis_id"] == aid

        detail = client.get(f"/analysis/{aid}")
        assert detail.status_code == 200
        assert detail.json()["startup_input"]["startup_name"] == "FinPulse Analytics"

        pdf_resp = client.get(f"/analysis/{aid}/pdf")
        assert pdf_resp.status_code == 200
        assert pdf_resp.headers["content-type"] == "application/pdf"
        assert pdf_resp.content[:4] == b"%PDF"

        delete_resp = client.delete(f"/analysis/{aid}")
        assert delete_resp.status_code == 200
        assert client.get(f"/analysis/{aid}").status_code == 404
    finally:
        app.dependency_overrides.clear()


def test_validation_error_on_invalid_input():
    client = TestClient(app)
    bad = _valid_startup_input()
    bad["startup_name"] = "A"  # too short (min_length=2)
    resp = client.post("/analyze-startup", json=bad)
    assert resp.status_code == 422
