# file: authentication.py
from django.contrib.auth.models import AnonymousUser
from rest_framework import authentication
from rest_framework_simplejwt.authentication import JWTAuthentication
from rest_framework_simplejwt.exceptions import InvalidToken, TokenError
import logging

logger = logging.getLogger(__name__)


class DualAuthentication(authentication.BaseAuthentication):
    """
    Session OR JWT authentication.

    Order:
        1. Django session (via AuthenticationMiddleware — _auth_user_id)
        2. JWT Bearer header
        3. JWT from 'access_token' cookie

    Stateless — JWT path doesn't touch the session.
    """

    def authenticate(self, request):
        # 1) Session
        session_user = self._get_session_user(request)
        if session_user and session_user.is_authenticated:
            return (session_user, None)

        # 2) JWT
        token = self._get_jwt_token(request)
        if token:
            validated = self._validate_jwt(token)
            if validated:
                return validated

        return None

    # ------------------------------------------------------------------
    def _get_session_user(self, request):
        """
        Use Django's built-in session auth (AuthenticationMiddleware).
        Django already checks `is_active` and password hash — no manual
        user lookup needed.
        """
        django_request = getattr(request, '_request', request)
        user = getattr(django_request, 'user', None)
        if user is None or not user.is_authenticated:
            return AnonymousUser()
        return user

    def _get_jwt_token(self, request):
        """Extract JWT from Authorization header or 'access_token' cookie."""
        header = request.META.get('HTTP_AUTHORIZATION', '')
        if header.startswith('Bearer '):
            return header[7:].strip()
        return request.COOKIES.get('access_token')

    def _validate_jwt(self, token):
        """Validate JWT with SimpleJWT. Return (user, token) or None."""
        try:
            auth = JWTAuthentication()
            validated = auth.get_validated_token(token)
            user = auth.get_user(validated)
            if user is None or not user.is_active:
                return None
            return (user, validated)

        except (InvalidToken, TokenError) as e:
            logger.debug("JWT validation failed: %s", e)
            return None
        except Exception as e:
            # Network/DB error etc. — don't crash the request, just reject.
            logger.warning("JWT validation error: %s", e, exc_info=True)
            return None


class CookieJWTAuthentication(JWTAuthentication):
    """
    JWT-only auth — header or cookie. Kept as an explicit fallback.
    """

    def authenticate(self, request):
        header = self.get_header(request)
        raw_token = self.get_raw_token(header) if header else request.COOKIES.get('access_token')
        if not raw_token:
            return None

        try:
            validated = self.get_validated_token(raw_token)
            user = self.get_user(validated)
            if user is None or not user.is_active:
                return None
            return (user, validated)
        except (InvalidToken, TokenError):
            return None