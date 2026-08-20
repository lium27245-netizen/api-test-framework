import os

import pytest
import yaml

DATA_DIR = os.path.join(os.path.dirname(__file__), "data")
CASES = yaml.safe_load(open(os.path.join(DATA_DIR, "ip_cases.yaml"), encoding="utf-8"))


class TestIpApi:
    @pytest.mark.parametrize("ip", CASES["valid_ips"])
    def test_valid_ip(self, client, ip):
        data = client.get("/api/ip/validate", params={"ip": ip})
        assert data["valid"] is True

    @pytest.mark.parametrize("ip", CASES["invalid_ips"])
    def test_invalid_ip(self, client, ip):
        data = client.get("/api/ip/validate", params={"ip": ip})
        assert data["valid"] is False

    @pytest.mark.parametrize("case", CASES["to_int_cases"])
    def test_ip_to_int(self, client, case):
        data = client.get("/api/ip/to_int", params={"ip": case["ip"]})
        assert data["value"] == case["expected"]

    def test_ip_to_int_invalid_returns_400(self, client):
        client.get("/api/ip/to_int", params={"ip": "bad.ip"}, expect_status=400)


class TestSubnetApi:
    @pytest.mark.parametrize("case", CASES["subnet_cases"])
    def test_calc_subnet_with_auth(self, client, login_token, case):
        client.set_token(login_token)
        data = client.get(
            "/api/subnet/calc",
            params={"ip": case["ip"], "prefix": case["prefix"]},
        )
        assert data["network"] == case["network"]
        assert data["broadcast"] == case["broadcast"]

    def test_calc_subnet_without_token_rejected(self, client):
        client.set_token("")
        client.get(
            "/api/subnet/calc",
            params={"ip": "192.168.1.1", "prefix": 24},
            expect_status=401,
        )

    def test_calc_subnet_invalid_prefix_rejected(self, client, login_token):
        client.set_token(login_token)
        client.get(
            "/api/subnet/calc",
            params={"ip": "192.168.1.1", "prefix": 33},
            expect_status=400,
        )