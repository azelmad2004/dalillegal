def test_me_requires_authentication(client):
    resp = client.get("/api/v1/auth/me")
    assert resp.status_code == 401


def test_admin_dashboard_forbidden_for_regular_user(auth_client):
    resp = auth_client.get("/api/v1/admin/dashboard")
    assert resp.status_code == 403


def test_admin_dashboard_allowed_for_admin(admin_client):
    resp = admin_client.get("/api/v1/admin/dashboard")
    assert resp.status_code == 200
    data = resp.json()
    assert "users_count" in data
