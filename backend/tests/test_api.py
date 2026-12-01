"""Integration tests for the FastAPI endpoints."""

def test_health_check(client):
    response = client.get("/health")
    assert response.status_code == 200
    assert response.json()["status"] == "ok"

def test_register_user(client):
    response = client.post(
        "/api/v1/auth/register",
        json={"email": "newuser@example.com", "password": "password123"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["email"] == "newuser@example.com"
    assert "id" in data
    assert "hashed_password" not in data

def test_login_user(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "login@example.com", "password": "password123"}
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "login@example.com", "password": "password123"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"

def test_login_wrong_password(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "wrongpass@example.com", "password": "password123"}
    )
    response = client.post(
        "/api/v1/auth/login",
        json={"email": "wrongpass@example.com", "password": "wrongpassword"}
    )
    assert response.status_code == 401

def test_protected_route_requires_auth(client):
    response = client.get("/api/v1/repositories/")
    assert response.status_code == 401

def test_create_repository_authenticated(client):
    client.post(
        "/api/v1/auth/register",
        json={"email": "repo@example.com", "password": "password123"}
    )
    login_res = client.post(
        "/api/v1/auth/login",
        json={"email": "repo@example.com", "password": "password123"}
    )
    token = login_res.json()["access_token"]
    headers = {"Authorization": f"Bearer {token}"}

    response = client.post(
        "/api/v1/repositories/",
        json={
            "name": "test-repo",
            "url": "https://github.com/test/test-repo.git",
            "default_branch": "main"
        },
        headers=headers
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "test-repo"
    assert data["url"] == "https://github.com/test/test-repo.git"
