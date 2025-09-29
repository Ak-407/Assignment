# Keycloak JWT verification helper using python-jose
import os
import requests
from jose import jwt, JWTError
from functools import wraps
from flask import request, jsonify, g

KEYCLOAK_BASE = os.getenv("KEYCLOAK_BASE", "http://localhost:8080")
REALM = os.getenv("KEYCLOAK_REALM", "todo-realm")
JWKS_URL = f"{KEYCLOAK_BASE}/realms/{REALM}/protocol/openid-connect/certs"
ISSUER = f"{KEYCLOAK_BASE}/realms/{REALM}"

# cache jwks
_jwks = None

def fetch_jwks():
    global _jwks
    if _jwks is None:
        r = requests.get(JWKS_URL, timeout=5)
        r.raise_for_status()
        _jwks = r.json()
    return _jwks

def verify_jwt(token):
    jwks = fetch_jwks()
    unverified_headers = jwt.get_unverified_header(token)
    kid = unverified_headers.get("kid")

    key = None
    for k in jwks.get("keys", []):
        if k.get("kid") == kid:
            key = k
            break
    if key is None:
        raise JWTError("Public key not found in JWKS")

    try:
        claims = jwt.decode(token, key, algorithms=unverified_headers["alg"], audience=None, issuer=ISSUER)
        return claims
    except JWTError as e:
        raise

def requires_auth(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        auth = request.headers.get("Authorization", None)
        if not auth:
            return jsonify({"error": "authorization_required"}), 401
        parts = auth.split()
        if parts[0].lower() != "bearer":
            return jsonify({"error": "invalid_header"}), 401
        token = parts[1]
        try:
            claims = verify_jwt(token)
            # set to flask.g for use in resolvers
            g.keycloak_claims = claims
            return f(*args, **kwargs)
        except Exception as e:
            return jsonify({"error": "invalid_token", "message": str(e)}), 401
    return wrapper
