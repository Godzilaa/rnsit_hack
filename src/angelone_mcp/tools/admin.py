"""Admin tools for Angel One MCP - credentials and connection management."""

import json
from typing import Optional
from mcp.server import FastMCP
from ..storage.credentials import CredentialStorage, CredentialError
from ..smartapi.auth import AuthManager, AuthError


def register_admin_tools(mcp: FastMCP, auth: AuthManager, storage: CredentialStorage):
    """Register admin tools with the MCP server.

    Args:
        mcp: FastMCP server instance
        auth: Authentication manager
        storage: Credential storage
    """

    @mcp.tool()
    def angelone_setup_credentials(
        api_key: str,
        client_code: str,
        password: str,
        totp_secret: Optional[str] = None
    ) -> str:
        """Configure Angel One API credentials.

        Store your Angel One API credentials securely for trading operations.

        Args:
            api_key: Your Angel One API key from smartapi.angelone.in
            client_code: Your Angel One client code (user ID)
            password: Your Angel One trading password
            totp_secret: Optional TOTP secret for auto-generating OTP

        Returns:
            Success message or error description
        """
        try:
            storage.save_credentials(
                api_key=api_key,
                client_code=client_code,
                password=password,
                totp_secret=totp_secret
            )
            return json.dumps({
                "success": True,
                "message": "Credentials saved successfully. Use angelone_check_connection to verify."
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "CREDENTIAL_SAVE_ERROR",
                    "message": f"Failed to save credentials: {str(e)}"
                }
            })

    @mcp.tool()
    def angelone_check_connection() -> str:
        """Verify Angel One connection and authentication status.

        Test if stored credentials are valid by attempting to login.

        Returns:
            Connection status and user info if successful
        """
        try:
            # Load credentials
            creds = storage.load_credentials()

            # Attempt login
            session = auth.login(
                api_key=creds["api_key"],
                client_code=creds["client_code"],
                password=creds["password"],
                totp_secret=creds.get("totp_secret")
            )

            return json.dumps({
                "success": True,
                "data": {
                    "user_id": session.user_id,
                    "name": session.name,
                    "email": session.email,
                    "message": "Connection successful. Ready to trade."
                }
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "NO_CREDENTIALS",
                    "message": str(e),
                    "suggestion": "Run angelone_setup_credentials to store your credentials first."
                }
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "AUTH_ERROR",
                    "message": str(e)
                }
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "CONNECTION_ERROR",
                    "message": f"Connection failed: {str(e)}"
                }
            })

    @mcp.tool()
    def angelone_logout() -> str:
        """Logout from Angel One and clear session.

        Returns:
            Logout status
        """
        try:
            creds = storage.load_credentials()
            auth.logout(creds["client_code"])
            return json.dumps({
                "success": True,
                "message": "Logged out successfully"
            })
        except CredentialError:
            return json.dumps({
                "success": True,
                "message": "No active session"
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "LOGOUT_ERROR",
                    "message": str(e)
                }
            })

    @mcp.tool()
    def angelone_clear_credentials() -> str:
        """Clear all stored Angel One credentials.

        Removes all stored credentials from secure storage.

        Returns:
            Success message
        """
        try:
            storage.clear_credentials()
            return json.dumps({
                "success": True,
                "message": "All credentials have been cleared"
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "CLEAR_ERROR",
                    "message": str(e)
                }
            })

    @mcp.tool()
    def angelone_get_login_url() -> str:
        """Get the Angel One OAuth login URL.

        Returns the URL to redirect user for OAuth login flow.

        Returns:
            Login URL for Angel One authentication
        """
        try:
            creds = storage.load_credentials()
            login_url = auth.get_login_url(creds["api_key"])
            return json.dumps({
                "success": True,
                "data": {
                    "login_url": login_url,
                    "message": "Visit this URL to authenticate with Angel One"
                }
            })
        except CredentialError:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "NO_CREDENTIALS",
                    "message": "Run angelone_setup_credentials first to set up your API key"
                }
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {
                    "code": "ERROR",
                    "message": str(e)
                }
            })