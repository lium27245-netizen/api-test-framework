import os
import subprocess
import sys
import time

import pytest
import requests

from common.request_util import RequestUtil

BASE_URL = os.environ.get("API_BASE_URL", "http://127.0.0.1:8000")


@pytest.fixture(scope="session")
def server():
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", "8000"],
        cwd=os.path.dirname(__file__),
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    for _ in range(50):
        try:
            requests.get(BASE_URL + "/health", timeout=2)
            break
        except requests.RequestException:
            time.sleep(0.2)
    yield BASE_URL
    proc.terminate()
    proc.wait(timeout=10)


@pytest.fixture(scope="session")
def client(server):
    return RequestUtil(server)


@pytest.fixture(scope="session")
def login_token(client):
    data = client.post("/api/login", json={"username": "admin", "password": "123456"})
    return data["token"]