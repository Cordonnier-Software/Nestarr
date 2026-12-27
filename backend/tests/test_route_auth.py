"""Anonymous requests must be refused everywhere except the listed public routes."""
import re

from fastapi.testclient import TestClient

from app.main import app

PUBLIC = {
    "GET /api/health", "GET /api/version", "GET /api/status",
    "POST /token", "POST /api/token", "POST /api/users",
    "GET /api/auth/setup/status", "POST /api/auth/setup",
    "GET /api/auth/google/status", "POST /api/auth/google", "POST /api/auth/logout",
    "GET /api/auth/oidc/status", "GET /api/auth/oidc/login", "POST /api/auth/oidc/callback",
    "POST /api/users/setup/first-admin",  # refuses once an admin exists
    "GET /{full_path}",
}


def test_private_routes_refuse_anonymous_requests():
    client = TestClient(app, raise_server_exceptions=False)
    paths = app.openapi()["paths"]
    assert len(paths) > 80, "route list looks incomplete"
    not_refused = []
    for path, operations in paths.items():
        url = re.sub(r"\{[^}]+\}", "00000000-0000-0000-0000-000000000000", path)
        for method in operations:
            name = f"{method.upper()} {path}"
            if name in PUBLIC:
                continue
            code = client.request(method.upper(), url).status_code
            if code != 401:
                not_refused.append(f"{name} -> {code}")
    assert not_refused == []
