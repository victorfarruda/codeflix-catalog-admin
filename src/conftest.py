import os
from datetime import datetime, timedelta, timezone

import jwt as pyjwt
import pytest
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from rest_framework.test import APIClient


@pytest.fixture(scope="session")
def rsa_key_pair():
    private_key = rsa.generate_private_key(
        public_exponent=65537,
        key_size=2048,
    )
    public_key_pem = private_key.public_key().public_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PublicFormat.SubjectPublicKeyInfo,
    ).decode()
    private_key_pem = private_key.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.TraditionalOpenSSL,
        encryption_algorithm=serialization.NoEncryption(),
    ).decode()
    return private_key_pem, public_key_pem


@pytest.fixture(scope="session")
def admin_jwt_token(rsa_key_pair):
    private_key_pem, _ = rsa_key_pair
    payload = {
        "aud": "account",
        "realm_access": {"roles": ["offline_access", "admin", "uma_authorization", "default-roles-codeflix"]},
        "exp": datetime.now(timezone.utc) + timedelta(hours=1),
    }
    return pyjwt.encode(payload, private_key_pem, algorithm="RS256")


@pytest.fixture(scope="session", autouse=True)
def patch_auth_public_key(rsa_key_pair):
    _, public_key_pem = rsa_key_pair
    original = os.environ.get("AUTH_PUBLIC_KEY")
    os.environ["AUTH_PUBLIC_KEY"] = public_key_pem
    yield
    if original is None:
        os.environ.pop("AUTH_PUBLIC_KEY", None)
    else:
        os.environ["AUTH_PUBLIC_KEY"] = original


@pytest.fixture(scope="session")
def api_client(admin_jwt_token) -> APIClient:
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION=f"Bearer {admin_jwt_token}")
    return client
