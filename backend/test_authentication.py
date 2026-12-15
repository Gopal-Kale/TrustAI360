
from types import SimpleNamespace

from fastapi.testclient import TestClient

import main


client = TestClient(main.app)


class MockQuery:
    def __init__(self, data):
        self.data = data

    def select(self, *args, **kwargs):
        return self

    def eq(self, *args, **kwargs):
        return self

    def limit(self, *args, **kwargs):
        return self

    def execute(self):
        return SimpleNamespace(data=self.data)


class MockUserClient:
    def __init__(self, profile_data):
        self.profile_data = profile_data

    def table(self, table_name):
        return MockQuery(self.profile_data)


def test_auth_missing_token():
    response = client.get("/api/auth/me")

    assert response.status_code == 401
    assert response.json()["detail"] == "Authentication token is required."


def test_auth_invalid_token(monkeypatch):
    def mock_get_user(token):
        raise Exception("Invalid token")

    mock_supabase = SimpleNamespace(
        auth=SimpleNamespace(get_user=mock_get_user)
    )

    monkeypatch.setattr(main, "supabase", mock_supabase)

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer invalid-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == (
        "Authentication failed. Please login again."
    )


def test_auth_profile_not_found(monkeypatch):
    mock_user = SimpleNamespace(id="test-user-123")

    mock_supabase = SimpleNamespace(
        auth=SimpleNamespace(
            get_user=lambda token: SimpleNamespace(user=mock_user)
        )
    )

    monkeypatch.setattr(main, "supabase", mock_supabase)

    monkeypatch.setattr(
        main,
        "get_user_supabase_client",
        lambda token: MockUserClient([])
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer valid-token"}
    )

    assert response.status_code == 403
    assert response.json()["detail"] == "User profile not found."


def test_auth_success(monkeypatch):
    mock_user = SimpleNamespace(id="test-user-123")

    mock_supabase = SimpleNamespace(
        auth=SimpleNamespace(
            get_user=lambda token: SimpleNamespace(user=mock_user)
        )
    )

    mock_client = MockUserClient([
        {"organization_id": "org-123"}
    ])

    monkeypatch.setattr(main, "supabase", mock_supabase)

    monkeypatch.setattr(
        main,
        "get_user_supabase_client",
        lambda token: mock_client
    )

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer valid-token"}
    )

    assert response.status_code == 200

    data = response.json()

    assert data["status"] == "success"
    assert data["user_id"] == "test-user-123"
    assert data["organization_id"] == "org-123"


def test_auth_user_not_returned(monkeypatch):
    mock_supabase = SimpleNamespace(
        auth=SimpleNamespace(
            get_user=lambda token: SimpleNamespace(user=None)
        )
    )

    monkeypatch.setattr(main, "supabase", mock_supabase)

    response = client.get(
        "/api/auth/me",
        headers={"Authorization": "Bearer valid-token"}
    )

    assert response.status_code == 401
    assert response.json()["detail"] == "Invalid authentication token."
