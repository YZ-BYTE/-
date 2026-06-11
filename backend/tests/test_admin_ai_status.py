import os

from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_admin_ai_status_reports_current_openai_status():
    previous_api_key = os.environ.get("OPENAI_API_KEY")
    previous_reasoning_model = os.environ.get("OPENAI_REASONING_MODEL")
    previous_embedding_model = os.environ.get("OPENAI_EMBEDDING_MODEL")
    os.environ["OPENAI_API_KEY"] = "test-key"
    os.environ["OPENAI_REASONING_MODEL"] = "gpt-4.1-mini"
    os.environ["OPENAI_EMBEDDING_MODEL"] = "text-embedding-3-small"
    try:
        response = client.get("/api/admin/ai/status")
        assert response.status_code == 200
        payload = response.json()["data"]
        assert payload["openai_configured"] is True
        assert payload["openai_client_available"] is True
        assert payload["reasoning_model"] == "gpt-4.1-mini"
        assert payload["embedding_model"] == "text-embedding-3-small"
        assert "embedding_count" in payload
    finally:
        if previous_api_key is None:
            os.environ.pop("OPENAI_API_KEY", None)
        else:
            os.environ["OPENAI_API_KEY"] = previous_api_key
        if previous_reasoning_model is None:
            os.environ.pop("OPENAI_REASONING_MODEL", None)
        else:
            os.environ["OPENAI_REASONING_MODEL"] = previous_reasoning_model
        if previous_embedding_model is None:
            os.environ.pop("OPENAI_EMBEDDING_MODEL", None)
        else:
            os.environ["OPENAI_EMBEDDING_MODEL"] = previous_embedding_model
