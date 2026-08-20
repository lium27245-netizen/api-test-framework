import requests


class RequestUtil:
    def __init__(self, base_url, token=""):
        self.base_url = base_url.rstrip("/")
        self.token = token

    def _headers(self, extra=None):
        headers = {"Content-Type": "application/json"}
        if self.token:
            headers["Authorization"] = f"Bearer {self.token}"
        if extra:
            headers.update(extra)
        return headers

    def set_token(self, token):
        self.token = token

    def get(self, path, params=None, expect_status=200):
        resp = requests.get(
            self.base_url + path, params=params, headers=self._headers(), timeout=10
        )
        assert resp.status_code == expect_status, (
            f"GET {path} 期望状态码 {expect_status}，实际 {resp.status_code}，"
            f"body={resp.text}"
        )
        return resp.json()

    def post(self, path, json=None, expect_status=200):
        resp = requests.post(
            self.base_url + path, json=json, headers=self._headers(), timeout=10
        )
        assert resp.status_code == expect_status, (
            f"POST {path} 期望状态码 {expect_status}，实际 {resp.status_code}，"
            f"body={resp.text}"
        )
        return resp.json()