import pytest
from fastapi.testclient import TestClient
from server.app.main import app

client = TestClient(app)

def test_health_check():
    response = client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert data["database"] == "connected"
    assert "app_name" in data

def test_student_login():
    response = client.post(
        "/api/auth/login",
        json={"email": "student@campusai.edu", "password": "Student@123456"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["email"] == "student@campusai.edu"
    assert data["user"]["role"] == "student"

def test_admin_login():
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@campusai.edu", "password": "Admin@123456"}
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["user"]["role"] == "admin"

def test_role_authorization_student_blocked_from_admin():
    # Login as student
    student_token = client.post(
        "/api/auth/login",
        json={"email": "student@campusai.edu", "password": "Student@123456"}
    ).json()["access_token"]

    # Student attempts to access admin analytics
    response = client.get(
        "/api/admin/analytics/overview",
        headers={"Authorization": f"Bearer {student_token}"}
    )
    assert response.status_code == 403
    assert response.json()["error"]["code"] == "FORBIDDEN"

def test_admin_can_access_analytics():
    admin_token = client.post(
        "/api/auth/login",
        json={"email": "admin@campusai.edu", "password": "Admin@123456"}
    ).json()["access_token"]

    response = client.get(
        "/api/admin/analytics/overview",
        headers={"Authorization": f"Bearer {admin_token}"}
    )
    assert response.status_code == 200
    data = response.json()
    assert data["total_documents"] >= 5
    assert data["active_documents"] >= 5

def test_chat_pipeline_known_question():
    student_token = client.post(
        "/api/auth/login",
        json={"email": "student@campusai.edu", "password": "Student@123456"}
    ).json()["access_token"]

    response = client.post(
        "/api/chat",
        headers={"Authorization": f"Bearer {student_token}"},
        json={
            "message": "When are the final semester end examinations?",
            "stream": False
        }
    )
    assert response.status_code == 200
    data = response.json()
    assert "content" in data
    assert data["status"] == "completed"
    assert any("Academic Calendar" in s["document_title"] for s in data["sources"])
