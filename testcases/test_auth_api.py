import pytest


class TestAuthApi:
    def test_login_success(self, client):
        data = client.post("/api/login", json={"username": "admin", "password": "123456"})
        assert "token" in data
        assert len(data["token"]) > 10

    @pytest.mark.parametrize(
        "username,password",
        [
            ("admin", "wrong"),
            ("nobody", "123456"),
            ("", ""),
        ],
    )
    def test_login_fail(self, client, username, password):
        client.post(
            "/api/login",
            json={"username": username, "password": password},
            expect_status=401,
        )
