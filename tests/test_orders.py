"""Tests for Angel One MCP Server."""

import pytest
from unittest.mock import Mock, patch, MagicMock
import sys
import os

# Add the src directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from angelone_mcp.storage.credentials import CredentialStorage, CredentialError
from angelone_mcp.smartapi.auth import AuthManager, AuthError, SessionInfo


class TestCredentialStorage:
    """Tests for credential storage."""

    def test_save_and_load_credentials(self, tmp_path):
        """Test saving and loading credentials."""
        storage = CredentialStorage(config_path=tmp_path)

        # Save credentials
        storage.save_credentials(
            api_key="test_key",
            client_code="test_code",
            password="test_pass",
            totp_secret="test_secret"
        )

        # Load credentials
        creds = storage.load_credentials()

        assert creds["api_key"] == "test_key"
        assert creds["client_code"] == "test_code"
        assert creds["password"] == "test_pass"
        assert creds["totp_secret"] == "test_secret"

    def test_load_nonexistent_credentials(self, tmp_path):
        """Test loading credentials when none exist."""
        storage = CredentialStorage(config_path=tmp_path)

        with pytest.raises(CredentialError):
            storage.load_credentials()

    def test_clear_credentials(self, tmp_path):
        """Test clearing credentials."""
        storage = CredentialStorage(config_path=tmp_path)

        storage.save_credentials(
            api_key="test_key",
            client_code="test_code",
            password="test_pass"
        )

        assert storage.has_credentials()

        storage.clear_credentials()

        assert not storage.has_credentials()


class TestAuthManager:
    """Tests for authentication manager."""

    def test_generate_totp(self):
        """Test TOTP generation."""
        auth = AuthManager()

        # Use a known TOTP secret (this is a test secret)
        totp_secret = "JBSWY3DPEHPK3PXP"
        totp = auth.generate_totp(totp_secret)

        # TOTP should be a 6-digit string
        assert len(totp) == 6
        assert totp.isdigit()

    def test_generate_totp_invalid(self):
        """Test TOTP generation with invalid secret."""
        auth = AuthManager()

        with pytest.raises(AuthError):
            auth.generate_totp("invalid_secret")

    @patch('angelone_mcp.smartapi.auth.SmartConnect')
    def test_login_success(self, mock_smart_connect):
        """Test successful login."""
        # Mock the SmartConnect class
        mock_instance = MagicMock()
        mock_smart_connect.return_value = mock_instance

        # Mock the generateSession response
        mock_instance.generateSession.return_value = {
            'status': True,
            'data': {
                'jwtToken': 'test_jwt',
                'refreshToken': 'test_refresh',
                'feedToken': 'test_feed'
            }
        }

        # Mock getProfile response
        mock_instance.getProfile.return_value = {
            'status': True,
            'data': {
                'clientcode': 'TEST123',
                'name': 'Test User',
                'email': 'test@example.com'
            }
        }

        auth = AuthManager()
        session = auth.login(
            api_key="test_key",
            client_code="TEST123",
            password="test_pass",
            totp="123456"
        )

        assert session.jwt_token == "test_jwt"
        assert session.refresh_token == "test_refresh"


if __name__ == "__main__":
    pytest.main([__file__, "-v"])