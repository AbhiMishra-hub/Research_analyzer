import io

import pytest
from fastapi.testclient import TestClient

from app.main import app
from app.api.dependencies import get_repository
from app.core.config import get_settings


@pytest.fixture
def client(tmp_path, monkeypatch):
    settings = get_settings()
    monkeypatch.setattr(settings, "database_url", f"sqlite:///{tmp_path / 'test.db'}")
    monkeypatch.setattr(settings, "storage_dir", tmp_path)
    get_repository.cache_clear()
    return TestClient(app)


def test_health(client):
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"


@pytest.mark.parametrize("filename,content_type", [
    ("notes.txt", "text/plain"),
    ("empty.pdf", "application/pdf"),
])
def test_pdf_upload_validation(client, filename, content_type):
    content = b"" if filename == "empty.pdf" else b"not a pdf"
    response = client.post(
        "/api/v1/papers/upload",
        files={"file": (filename, io.BytesIO(content), content_type)},
    )
    assert response.status_code == 400


def test_missing_paper(client):
    response = client.get("/api/v1/papers/does-not-exist")
    assert response.status_code == 404
    chat = client.post("/api/v1/papers/does-not-exist/chat", json={"question": "What is the method?"})
    assert chat.status_code == 404


def test_chat_validation(client):
    response = client.post("/api/v1/papers/fake/chat", json={"question": " "})
    assert response.status_code == 422
