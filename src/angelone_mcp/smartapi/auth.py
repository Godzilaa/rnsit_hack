"""Authentication and session management for Angel One SmartAPI."""

import sys
import os

# Add the SmartAPI library to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'smartapi-python'))

import pyotp
from typing import Optional, Tuple
from dataclasses import dataclass
from logzero import logger


@dataclass
class SessionInfo:
    """Session information after successful login."""
    jwt_token: str
    refresh_token: str
    feed_token: str
    user_id: str
    name: str = ""
    email: str = ""


class AuthError(Exception):
    """Authentication error."""
    pass


class AuthManager:
    """Manages Angel One SmartAPI authentication."""

    def __init__(self):
        """Initialize auth manager."""
        self._session: Optional[SessionInfo] = None
        self._smart_api = None

    def get_login_url(self, api_key: str) -> str:
        """Generate OAuth login URL.

        Args:
            api_key: Angel One API key

        Returns:
            Login URL for user authentication
        """
        from SmartApi.smartConnect import SmartConnect
        smart_api = SmartConnect(api_key=api_key)
        return smart_api.login_url()

    def generate_totp(self, totp_secret: str) -> str:
        """Generate TOTP from secret.

        Args:
            totp_secret: TOTP secret key

        Returns:
            6-digit TOTP code
        """
        try:
            totp = pyotp.TOTP(totp_secret)
            return totp.now()
        except Exception as e:
            raise AuthError(f"Failed to generate TOTP: {e}")

    def login(
        self,
        api_key: str,
        client_code: str,
        password: str,
        totp_secret: Optional[str] = None,
        totp: Optional[str] = None
    ) -> SessionInfo:
        """Login to Angel One SmartAPI.

        Args:
            api_key: Angel One API key
            client_code: Angel One client code
            password: Trading password
            totp_secret: TOTP secret for auto-generation
            totp: Manual TOTP code (if totp_secret not provided)

        Returns:
            SessionInfo with tokens

        Raises:
            AuthError: If login fails
        """
        from SmartApi.smartConnect import SmartConnect

        try:
            smart_api = SmartConnect(api_key=api_key)

            # Generate TOTP if secret provided
            if totp_secret:
                totp_code = self.generate_totp(totp_secret)
            elif totp:
                totp_code = totp
            else:
                raise AuthError("Either totp_secret or totp must be provided")

            # Generate session
            data = smart_api.generateSession(client_code, password, totp_code)

            if not data or not data.get('status'):
                error_msg = data.get('message', 'Unknown error') if data else 'No response'
                raise AuthError(f"Login failed: {error_msg}")

            # Extract tokens
            jwt_token = data['data']['jwtToken']
            refresh_token = data['data']['refreshToken']
            feed_token = data['data']['feedToken']

            # Get user profile
            profile = smart_api.getProfile(refresh_token)
            user_id = profile.get('data', {}).get('clientcode', client_code)
            name = profile.get('data', {}).get('name', '')
            email = profile.get('data', {}).get('email', '')

            # Store session
            self._session = SessionInfo(
                jwt_token=jwt_token,
                refresh_token=refresh_token,
                feed_token=feed_token,
                user_id=user_id,
                name=name,
                email=email
            )
            self._smart_api = smart_api

            logger.info(f"Successfully logged in as {user_id}")
            return self._session

        except AuthError:
            raise
        except Exception as e:
            logger.error(f"Login error: {e}")
            raise AuthError(f"Login failed: {e}")

    def logout(self, client_code: str) -> bool:
        """Logout from Angel One SmartAPI.

        Args:
            client_code: Angel One client code

        Returns:
            True if logout successful
        """
        if self._smart_api:
            try:
                result = self._smart_api.terminateSession(client_code)
                self._session = None
                self._smart_api = None
                return True
            except Exception as e:
                logger.error(f"Logout error: {e}")
                return False
        return True

    def refresh_tokens(self) -> SessionInfo:
        """Refresh session tokens.

        Returns:
            Updated SessionInfo

        Raises:
            AuthError: If refresh fails
        """
        if not self._session or not self._smart_api:
            raise AuthError("No active session to refresh")

        try:
            result = self._smart_api.generateToken(self._session.refresh_token)
            if result and result.get('status'):
                self._session.jwt_token = result['data']['jwtToken']
                self._session.refresh_token = result['data']['refreshToken']
                self._session.feed_token = result['data']['feedToken']
                return self._session
            else:
                raise AuthError("Token refresh failed")
        except Exception as e:
            raise AuthError(f"Token refresh failed: {e}")

    def get_client(self):
        """Get the authenticated SmartAPI client.

        Returns:
            SmartConnect instance

        Raises:
            AuthError: If not authenticated
        """
        if not self._smart_api:
            raise AuthError("Not authenticated. Call login() first.")
        return self._smart_api

    def get_session(self) -> Optional[SessionInfo]:
        """Get current session info.

        Returns:
            SessionInfo or None if not authenticated
        """
        return self._session

    def is_authenticated(self) -> bool:
        """Check if currently authenticated.

        Returns:
            True if authenticated
        """
        return self._session is not None and self._smart_api is not None