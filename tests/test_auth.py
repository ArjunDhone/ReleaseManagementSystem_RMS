import pytest
from fastapi.testclient import TestClient
from unittest.mock import MagicMock, patch
from main import app
from app.utils.enums import UserRole

client = TestClient(app)


def make_user(role=UserRole.DEVELOPER):
    user = MagicMock()
    user.id = 1
    user.employee_id = "EMP001"
    user.full_name = "Test User"
    user.email = "test@bank.com"
    user.role = role
    user.is_active = True
    user.department = "Technology"
    user.last_login = None
    return user


def test_register_success():
    with patch("app.services.auth_service.AuthService.register") as mock_reg:
        mock_reg.return_value = make_user()
        response = client.post("/api/v1/auth/register", json={
            "employee_id": "EMP001",
            "full_name": "Test User",
            "email": "test@bank.com",
            "password": "SecurePass123",
            "role": "developer",
        })
    assert response.status_code == 201


def test_login_success():
    with patch("app.services.auth_service.AuthService.login") as mock_login:
        mock_login.return_value = MagicMock(
            access_token="access_token_here",
            refresh_token="refresh_token_here",
            token_type="bearer",
        )
        response = client.post("/api/v1/auth/login", json={
            "email": "test@bank.com",
            "password": "SecurePass123",
        })
    assert response.status_code == 200


def test_login_wrong_credentials():
    from fastapi import HTTPException
    with patch("app.services.auth_service.AuthService.login") as mock_login:
        mock_login.side_effect = HTTPException(status_code=401, detail="Incorrect email or password")
        response = client.post("/api/v1/auth/login", json={
            "email": "wrong@bank.com",
            "password": "WrongPass",
        })
    assert response.status_code == 401
