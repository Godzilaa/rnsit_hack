"""Portfolio tools for Angel One MCP - positions, holdings, P&L."""

import json
from typing import Optional
from mcp.server import FastMCP
from ..smartapi.auth import AuthManager, AuthError
from ..smartapi.client import SmartAPIClient, SmartAPIError
from ..storage.credentials import CredentialStorage, CredentialError


def _ensure_authenticated(auth: AuthManager, storage: CredentialStorage):
    """Ensure we have an authenticated session."""
    if not auth.is_authenticated():
        creds = storage.load_credentials()
        auth.login(
            api_key=creds["api_key"],
            client_code=creds["client_code"],
            password=creds["password"],
            totp_secret=creds.get("totp_secret")
        )


def register_portfolio_tools(mcp: FastMCP, auth: AuthManager, client: SmartAPIClient, storage: CredentialStorage):
    """Register portfolio tools with the MCP server.

    Args:
        mcp: FastMCP server instance
        auth: Authentication manager
        client: SmartAPI client
        storage: Credential storage
    """

    @mcp.tool()
    def angelone_get_positions() -> str:
        """Get current open positions.

        Returns all intraday and delivery positions currently held.

        Returns:
            List of open positions with details
        """
        try:
            _ensure_authenticated(auth, storage)

            positions = client.get_positions()

            return json.dumps({
                "success": True,
                "data": positions
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "POSITIONS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_holdings() -> str:
        """Get long-term holdings.

        Returns all long-term holdings in demat account.

        Returns:
            List of holdings with current values
        """
        try:
            _ensure_authenticated(auth, storage)

            holdings = client.get_holdings()

            return json.dumps({
                "success": True,
                "data": holdings
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "HOLDINGS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_all_holdings() -> str:
        """Get all holdings across multiple segments.

        Returns holdings from all segments (equity, commodity, etc.)

        Returns:
            Complete list of holdings
        """
        try:
            _ensure_authenticated(auth, storage)

            holdings = client.get_all_holdings()

            return json.dumps({
                "success": True,
                "data": holdings
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "HOLDINGS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_rms_limit() -> str:
        """Get Risk Management System (RMS) limits.

        Returns account limits including available margin, used margin, etc.

        Returns:
            RMS limit details
        """
        try:
            _ensure_authenticated(auth, storage)

            limits = client.get_rms_limit()

            return json.dumps({
                "success": True,
                "data": limits
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "RMS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_pnl() -> str:
        """Get P&L summary from positions.

        Calculates P&L from open positions.

        Returns:
            P&L summary
        """
        try:
            _ensure_authenticated(auth, storage)

            positions = client.get_positions()

            # Calculate P&L summary
            total_pnl = 0
            positions_list = positions if isinstance(positions, list) else []

            for pos in positions_list:
                pnl = float(pos.get('pnl', 0) or 0)
                total_pnl += pnl

            return json.dumps({
                "success": True,
                "data": {
                    "total_pnl": total_pnl,
                    "position_count": len(positions_list),
                    "positions": positions_list
                }
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "PNL_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_convert_position(
        symbol: str,
        symbol_token: str,
        transaction_type: str,
        position_type: str,
        quantity: int,
        exchange: str = "NSE",
        product_type_old: str = "DELIVERY",
        product_type_new: str = "MARGIN"
    ) -> str:
        """Convert position from one product type to another.

        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
            transaction_type: "BUY" or "SELL"
            position_type: "DAY" or "OVERNIGHT"
            quantity: Quantity to convert
            exchange: Exchange (default: NSE)
            product_type_old: Current product type
            product_type_new: New product type

        Returns:
            Conversion status
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.convert_position(
                symbol=symbol,
                symbol_token=symbol_token,
                transaction_type=transaction_type.upper(),
                position_type=position_type.upper(),
                quantity=quantity,
                exchange=exchange.upper(),
                product_type_old=product_type_old.upper(),
                product_type_new=product_type_new.upper()
            )

            return json.dumps({
                "success": True,
                "data": {
                    "message": "Position converted successfully",
                    "details": result
                }
            })

        except CredentialError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "NO_CREDENTIALS", "message": str(e)}
            })
        except AuthError as e:
            return json.dumps({
                "success": False,
                "error": {"code": "AUTH_ERROR", "message": str(e)}
            })
        except SmartAPIError as e:
            return json.dumps({
                "success": False,
                "error": {"code": e.code or "CONVERT_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })