"""Integration test cho xác thực, cookie HttpOnly, CSRF và Refresh Token rotation."""

import pytest
from fastapi.testclient import TestClient

from app.core.security import ACCESS_COOKIE_NAME, REFRESH_COOKIE_NAME
from tests.conftest import (
    INACTIVE_PASSWORD,
    INACTIVE_USERNAME,
    MANAGER_PASSWORD,
    MANAGER_USERNAME,
    login_as,
)

pytestmark = pytest.mark.integration


def test_login_sets_access_and_refresh_cookies_and_returns_profile(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": MANAGER_USERNAME, "password": MANAGER_PASSWORD},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["username"] == MANAGER_USERNAME
    assert body["role"] == "manager"
    assert len(body["csrf_token"]) >= 32
    assert ACCESS_COOKIE_NAME in response.cookies
    assert REFRESH_COOKIE_NAME in response.cookies

    me_res = client.get("/api/v1/auth/me")
    assert me_res.status_code == 200
    assert me_res.json()["username"] == MANAGER_USERNAME


def test_login_wrong_password_returns_401(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": MANAGER_USERNAME, "password": "SaiMatKhau@123"},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_inactive_user_returns_401(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": INACTIVE_USERNAME, "password": INACTIVE_PASSWORD},
    )
    assert response.status_code == 401
    assert response.json()["error"]["code"] == "INVALID_CREDENTIALS"


def test_login_unicode_password_over_72_bytes_returns_422(client: TestClient):
    response = client.post(
        "/api/v1/auth/login",
        json={"username": MANAGER_USERNAME, "password": "á" * 37},
    )
    assert response.status_code == 422
    assert response.json()["error"]["code"] == "VALIDATION_ERROR"


def test_mutating_request_without_or_wrong_csrf_returns_403(
    client: TestClient, seeded_data
):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    payload = {
        "school_year_id": seeded_data.year.id,
        "name": "10A9",
        "level": 10,
    }

    client.headers.pop("X-CSRF-Token", None)
    missing_res = client.post("/api/v1/classes", json=payload)
    assert missing_res.status_code == 403
    assert missing_res.json()["error"]["code"] == "CSRF_INVALID"

    client.headers["X-CSRF-Token"] = "invalid-csrf-token"
    wrong_res = client.post("/api/v1/classes", json=payload)
    assert wrong_res.status_code == 403
    assert wrong_res.json()["error"]["code"] == "CSRF_INVALID"


def test_refresh_rotates_tokens_and_works_without_access_cookie(client: TestClient):
    initial = login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    old_csrf = initial["csrf_token"]

    # Xóa access cookie để mô phỏng Access Token đã hết hạn
    client.cookies.delete(ACCESS_COOKIE_NAME)
    assert client.get("/api/v1/auth/me").status_code == 401

    refresh_res = client.post("/api/v1/auth/refresh")
    assert refresh_res.status_code == 200
    refreshed = refresh_res.json()
    assert refreshed["username"] == MANAGER_USERNAME
    assert refreshed["csrf_token"] != old_csrf
    assert ACCESS_COOKIE_NAME in refresh_res.cookies
    assert REFRESH_COOKIE_NAME in refresh_res.cookies

    # Phiên mới hoạt động bình thường với /auth/me
    assert client.get("/api/v1/auth/me").status_code == 200


def test_logout_clears_cookies_and_invalidates_session(client: TestClient):
    login_as(client, MANAGER_USERNAME, MANAGER_PASSWORD)
    logout_res = client.post("/api/v1/auth/logout")
    assert logout_res.status_code == 200
    assert logout_res.json()["message"] == "Đã đăng xuất."

    assert client.get("/api/v1/auth/me").status_code == 401
    assert client.post("/api/v1/auth/refresh").status_code == 401
