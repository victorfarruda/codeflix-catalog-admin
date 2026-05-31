import dotenv
import jwt
import os

from src.core._shared.infrastructure.auth.auth_service_interface import AuthServiceInterface


class JwtAuthService(AuthServiceInterface):
    def __init__(self, token: str):
        self.token = token.replace('Bearer ', '', 1)
        self.public_key = os.getenv('AUTH_PUBLIC_KEY')

    def _decode_token(self):
        try:
            return jwt.decode(self.token, self.public_key, algorithms=['RS256'], audience='account')
        except jwt.PyJWTError as e:
            raise {}

    def is_authenticated(self) -> bool:
        return bool(self._decode_token())

    def has_role(self, role: str) -> bool:
        decoded_token = self._decode_token()
        realm_access = decoded_token.get('realm_access', {})
        return role in realm_access.get('roles', [])
    