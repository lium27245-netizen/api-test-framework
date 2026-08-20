import hashlib
import time
import uuid

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel

app = FastAPI(title="网络工具 API", version="1.0.0")

USERS = {"admin": "123456"}

TOKENS = {}


class LoginRequest(BaseModel):
    username: str
    password: str


def is_valid_ip(ip):
    if not isinstance(ip, str):
        return False
    parts = ip.split(".")
    if len(parts) != 4:
        return False
    for part in parts:
        if not part.isdigit():
            return False
        if part.startswith("0") and len(part) > 1:
            return False
        if not 0 <= int(part) <= 255:
            return False
    return True


def ip_to_int(ip):
    result = 0
    for part in ip.split("."):
        result = result * 256 + int(part)
    return result


def int_to_ip(n):
    return ".".join(str((n >> shift) & 0xFF) for shift in (24, 16, 8, 0))


def require_auth(authorization):
    if not authorization or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="missing token")
    token = authorization.removeprefix("Bearer ").strip()
    if token not in TOKENS:
        raise HTTPException(status_code=401, detail="invalid token")
    if TOKENS[token]["expire"] < time.time():
        raise HTTPException(status_code=401, detail="token expired")
    return TOKENS[token]["username"]


@app.post("/api/login")
def login(req: LoginRequest):
    if USERS.get(req.username) != req.password:
        raise HTTPException(status_code=401, detail="invalid username or password")
    token = uuid.uuid4().hex
    TOKENS[token] = {"username": req.username, "expire": time.time() + 3600}
    return {"token": token}


@app.get("/api/ip/validate")
def validate_ip(ip: str):
    return {"ip": ip, "valid": is_valid_ip(ip)}


@app.get("/api/ip/to_int")
def api_ip_to_int(ip: str):
    if not is_valid_ip(ip):
        raise HTTPException(status_code=400, detail=f"invalid ip: {ip}")
    return {"ip": ip, "value": ip_to_int(ip)}


@app.get("/api/subnet/calc")
def calc_subnet(ip: str, prefix: int, authorization: str = Header(default="")):
    require_auth(authorization)
    if not is_valid_ip(ip):
        raise HTTPException(status_code=400, detail=f"invalid ip: {ip}")
    if not 0 <= prefix <= 32:
        raise HTTPException(status_code=400, detail=f"invalid prefix: {prefix}")
    ip_num = ip_to_int(ip)
    mask = (0xFFFFFFFF << (32 - prefix)) & 0xFFFFFFFF if prefix > 0 else 0
    network = ip_num & mask
    broadcast = network | (0xFFFFFFFF & ~mask)
    return {
        "ip": ip,
        "prefix": prefix,
        "network": int_to_ip(network),
        "broadcast": int_to_ip(broadcast),
    }


@app.get("/health")
def health():
    return {"status": "ok"}