"""API rules that protect the service: auth, rate limit, size limit, RPC allowlist."""

from app import main

WALLET = "11111111111111111111111111111111"


def test_health_needs_no_key(client):
    assert client.get("/health", headers={"X-API-Key": ""}).json()["status"] == "ok"


def test_wrong_key_is_rejected(client):
    assert client.get("/api/ai/agents", headers={"X-API-Key": "wrong"}).status_code == 401


def test_rate_limit_is_per_client(client, monkeypatch):
    monkeypatch.setattr(main, "RATE_LIMIT_RPM", 2)
    first, second = {"X-Forwarded-For": "1.1.1.1"}, {"X-Forwarded-For": "2.2.2.2"}
    codes = [client.get("/api/ai/agents", headers=first).status_code for _ in range(3)]
    assert codes == [200, 200, 429]
    assert client.get("/api/ai/agents", headers=second).status_code == 200


def test_oversized_body_is_rejected(client):
    response = client.post("/api/ai/ask", content=b"x" * (main.MAX_BODY_BYTES + 1))
    assert response.status_code == 413


def test_rpc_proxy_blocks_methods_the_app_does_not_use(client, monkeypatch):
    from app.routes import proxy_routes

    monkeypatch.setattr(proxy_routes, "HELIUS_RPC_URL", "https://rpc.invalid")
    response = client.post("/api/proxy/rpc", json={"method": "sendTransaction", "params": []})
    assert response.status_code == 403


def test_invalid_wallet_address_is_rejected(client):
    body = {
        "wallet_address": "0" * 40,
        "total_value_usd": 1,
        "change_24h_percent": 0,
        "tokens": [{"symbol": "SOL", "balance": 1, "usd_value": 1}],
    }
    assert client.post("/api/ai/summary", json=body).status_code == 422


def test_portfolio_size_is_capped(client):
    token = {"symbol": "SOL", "balance": 1, "usd_value": 1}
    body = {"wallet_address": WALLET, "tokens": [token] * 51}
    assert client.post("/api/ai/deep-analysis", json=body).status_code == 422
