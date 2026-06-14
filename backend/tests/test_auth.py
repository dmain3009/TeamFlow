def test_login_success(client, admin_user):
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@teamflow.local", "password": "admin12345"},
    )
    assert response.status_code == 200
    data = response.json()
    assert "access_token" in data
    assert data["token_type"] == "bearer"
    assert data["user"]["email"] == "admin@teamflow.local"
    assert data["user"]["role"] == "admin"


def test_login_bad_password(client, admin_user):
    response = client.post(
        "/api/auth/login",
        json={"email": "admin@teamflow.local", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_role_check_forbidden(client, member_user):
    headers = {
        "Authorization": f"Bearer {client.post('/api/auth/login', json={'email': 'member@teamflow.local', 'password': 'member12345'}).json()['access_token']}"
    }
    response = client.get("/api/users", headers=headers)
    assert response.status_code == 403
