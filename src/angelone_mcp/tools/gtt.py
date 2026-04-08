"""GTT (Good Till Triggered) tools for Angel One MCP."""

import json
from typing import Optional, List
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


def register_gtt_tools(mcp: FastMCP, auth: AuthManager, client: SmartAPIClient, storage: CredentialStorage):
    """Register GTT tools with the MCP server.

    Args:
        mcp: FastMCP server instance
        auth: Authentication manager
        client: SmartAPI client
        storage: Credential storage
    """

    @mcp.tool()
    def angelone_place_gtt(
        symbol: str,
        symbol_token: str,
        exchange: str,
        product_type: str,
        transaction_type: str,
        price: float,
        quantity: int,
        trigger_price: float,
        time_period: int = 365,
        disclosed_quantity: Optional[int] = None
    ) -> str:
        """Place a Good Till Triggered (GTT) order.

        GTT orders remain active until triggered or cancelled.

        Args:
            symbol: Trading symbol (e.g., "RELIANCE-EQ")
            symbol_token: Symbol token from Angel One
            exchange: Exchange ("NSE" or "BSE")
            product_type: "DELIVERY", "MARGIN", etc.
            transaction_type: "BUY" or "SELL"
            price: Limit price after trigger
            quantity: Number of shares
            trigger_price: Price at which order becomes active
            time_period: Validity in days (default: 365)
            disclosed_quantity: Disclosed quantity (optional)

        Returns:
            GTT rule ID
        """
        try:
            _ensure_authenticated(auth, storage)

            gtt_id = client.create_gtt_order(
                symbol=symbol,
                symbol_token=symbol_token,
                exchange=exchange.upper(),
                product_type=product_type.upper(),
                transaction_type=transaction_type.upper(),
                price=price,
                quantity=quantity,
                trigger_price=trigger_price,
                time_period=time_period,
                disclosed_quantity=disclosed_quantity
            )

            return json.dumps({
                "success": True,
                "data": {
                    "gtt_id": gtt_id,
                    "symbol": symbol,
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "trigger_price": trigger_price,
                    "price": price,
                    "message": f"GTT order placed successfully. ID: {gtt_id}"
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
                "error": {"code": e.code or "GTT_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_modify_gtt(
        gtt_id: str,
        symbol: str,
        symbol_token: str,
        exchange: str,
        product_type: str,
        transaction_type: str,
        price: float,
        quantity: int,
        trigger_price: float,
        time_period: int = 365
    ) -> str:
        """Modify an existing GTT order.

        Args:
            gtt_id: GTT rule ID to modify
            symbol: Trading symbol
            symbol_token: Symbol token
            exchange: Exchange
            product_type: Product type
            transaction_type: "BUY" or "SELL"
            price: New limit price
            quantity: New quantity
            trigger_price: New trigger price
            time_period: New validity in days

        Returns:
            Modification status
        """
        try:
            _ensure_authenticated(auth, storage)

            result_id = client.modify_gtt_order(
                gtt_id=gtt_id,
                symbol=symbol,
                symbol_token=symbol_token,
                exchange=exchange.upper(),
                product_type=product_type.upper(),
                transaction_type=transaction_type.upper(),
                price=price,
                quantity=quantity,
                trigger_price=trigger_price,
                time_period=time_period
            )

            return json.dumps({
                "success": True,
                "data": {
                    "gtt_id": result_id,
                    "message": "GTT order modified successfully"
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
                "error": {"code": e.code or "GTT_MODIFY_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_cancel_gtt(gtt_id: str, symbol_token: str, exchange: str = "NSE") -> str:
        """Cancel a GTT order.

        Args:
            gtt_id: GTT rule ID to cancel
            symbol_token: Symbol token
            exchange: Exchange (default: NSE)

        Returns:
            Cancellation status
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.cancel_gtt_order(
                gtt_id=gtt_id,
                symbol_token=symbol_token,
                exchange=exchange.upper()
            )

            return json.dumps({
                "success": True,
                "data": {
                    "gtt_id": gtt_id,
                    "message": "GTT order cancelled successfully",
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
                "error": {"code": e.code or "GTT_CANCEL_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_gtt_orders(status: Optional[List[str]] = None, page: int = 1, count: int = 10) -> str:
        """Get list of GTT orders.

        Args:
            status: Filter by status - ["FORALL"], ["ACTIVE"], ["CANCELLED"], etc.
            page: Page number (default: 1)
            count: Items per page (default: 10)

        Returns:
            List of GTT orders
        """
        try:
            _ensure_authenticated(auth, storage)

            if status is None:
                status = ["FORALL"]

            result = client.get_gtt_orders(status=status, page=page, count=count)

            return json.dumps({
                "success": True,
                "data": result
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
                "error": {"code": e.code or "GTT_LIST_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_gtt_details(gtt_id: str) -> str:
        """Get details of a specific GTT order.

        Args:
            gtt_id: GTT rule ID

        Returns:
            GTT order details
        """
        try:
            _ensure_authenticated(auth, storage)

            details = client.get_gtt_details(gtt_id)

            return json.dumps({
                "success": True,
                "data": details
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
                "error": {"code": e.code or "GTT_DETAILS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })