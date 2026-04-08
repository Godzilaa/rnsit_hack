"""Secure credential storage using OS keyring or encrypted file."""

import json
import os
from pathlib import Path
from typing import Optional
from cryptography.fernet import Fernet
import hashlib
import base64

try:
    import keyring
    KEYRING_AVAILABLE = True
except ImportError:
    KEYRING_AVAILABLE = False

SERVICE_NAME = "angelone-mcp"


class CredentialError(Exception):
    """Error related to credential storage."""
    pass


class CredentialStorage:
    """Secure credential storage for Angel One API credentials."""

    def __init__(self, config_path: Optional[Path] = None):
        """Initialize credential storage.

        Args:
            config_path: Optional custom path for credential file
        """
        self.use_keyring = KEYRING_AVAILABLE
        self.config_dir = config_path or Path.home() / ".config" / "angelone-mcp"
        self.config_dir.mkdir(parents=True, exist_ok=True)
        self._key_cache: Optional[bytes] = None

    def _get_encryption_key(self) -> bytes:
        """Generate or retrieve encryption key based on machine ID."""
        if self._key_cache:
            return self._key_cache

        # Use machine-specific key for encryption
        machine_id = os.uname().machine + os.uname().sysname
        key = hashlib.sha256(f"angelone-mcp-{machine_id}".encode()).digest()
        self._key_cache = base64.urlsafe_b64encode(key)
        return self._key_cache

    def _encrypt(self, data: str) -> str:
        """Encrypt sensitive data."""
        key = self._get_encryption_key()
        f = Fernet(key)
        return f.encrypt(data.encode()).decode()

    def _decrypt(self, data: str) -> str:
        """Decrypt sensitive data."""
        key = self._get_encryption_key()
        f = Fernet(key)
        return f.decrypt(data.encode()).decode()

    def save_credentials(
        self,
        api_key: str,
        client_code: str,
        password: str,
        totp_secret: Optional[str] = None
    ) -> None:
        """Save credentials securely.

        Args:
            api_key: Angel One API key
            client_code: Angel One client code
            password: Trading password
            totp_secret: Optional TOTP secret for auto-OTP
        """
        creds = {
            "api_key": api_key,
            "client_code": client_code,
            "password": password,
            "totp_secret": totp_secret
        }

        if self.use_keyring:
            try:
                keyring.set_password(SERVICE_NAME, "api_key", api_key)
                keyring.set_password(SERVICE_NAME, "client_code", client_code)
                keyring.set_password(SERVICE_NAME, "password", password)
                if totp_secret:
                    keyring.set_password(SERVICE_NAME, "totp_secret", totp_secret)
                return
            except Exception:
                # Fall back to encrypted file
                self.use_keyring = False

        # Store in encrypted file
        creds_file = self.config_dir / "credentials.enc"
        encrypted_data = self._encrypt(json.dumps(creds))
        creds_file.write_text(encrypted_data)

    def load_credentials(self) -> dict:
        """Load credentials from storage.

        Returns:
            Dictionary with credentials

        Raises:
            CredentialError: If credentials not found
        """
        if self.use_keyring:
            try:
                api_key = keyring.get_password(SERVICE_NAME, "api_key")
                client_code = keyring.get_password(SERVICE_NAME, "client_code")
                password = keyring.get_password(SERVICE_NAME, "password")
                totp_secret = keyring.get_password(SERVICE_NAME, "totp_secret")

                if api_key and client_code and password:
                    return {
                        "api_key": api_key,
                        "client_code": client_code,
                        "password": password,
                        "totp_secret": totp_secret
                    }
            except Exception:
                self.use_keyring = False

        # Try encrypted file
        creds_file = self.config_dir / "credentials.enc"
        if creds_file.exists():
            try:
                encrypted_data = creds_file.read_text()
                decrypted_data = self._decrypt(encrypted_data)
                return json.loads(decrypted_data)
            except Exception as e:
                raise CredentialError(f"Failed to decrypt credentials: {e}")

        raise CredentialError("No credentials found. Run angelone_setup_credentials first.")

    def clear_credentials(self) -> None:
        """Clear all stored credentials."""
        if self.use_keyring:
            try:
                for key in ["api_key", "client_code", "password", "totp_secret"]:
                    keyring.delete_password(SERVICE_NAME, key)
            except Exception:
                pass

        creds_file = self.config_dir / "credentials.enc"
        if creds_file.exists():
            creds_file.unlink()

    def has_credentials(self) -> bool:
        """Check if credentials are stored."""
        try:
            self.load_credentials()
            return True
        except CredentialError:
            return False