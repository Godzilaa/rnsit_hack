"""Order tools for Angel One MCP - place, modify, cancel orders."""

import json
from typing import Optional
from mcp.server import FastMCP
from ..smartapi.auth import AuthManager, AuthError
from ..smartapi.client import SmartAPIClient, SmartAPIError
from ..storage.credentials import CredentialStorage, CredentialError


def _ensure_authenticated(auth: AuthManager, storage: CredentialStorage):
    """Ensure we have an authenticated session.

    Args:
        auth: Auth manager
        storage: Credential storage

    Raises:
        CredentialError: If credentials not found
        AuthError: If authentication fails
    """
    if not auth.is_authenticated():
        creds = storage.load_credentials()
        auth.login(
            api_key=creds["api_key"],
            client_code=creds["client_code"],
            password=creds["password"],
            totp_secret=creds.get("totp_secret")
        )


def register_order_tools(mcp: FastMCP, auth: AuthManager, client: SmartAPIClient, storage: CredentialStorage):
    """Register order tools with the MCP server.

    Args:
        mcp: FastMCP server instance
        auth: Authentication manager
        client: SmartAPI client
        storage: Credential storage
    """

    @mcp.tool()
    def angelone_place_order(
        symbol: str,
        symbol_token: str,
        transaction_type: str,
        quantity: int,
        order_type: str,
        price: Optional[float] = None,
        exchange: str = "NSE",
        product_type: str = "DELIVERY",
        variety: str = "NORMAL",
        stoploss: Optional[float] = None,
        squareoff: Optional[float] = None,
        disclosed_quantity: Optional[int] = None
    ) -> str:
        """Place a buy or sell order on Angel One.

        Args:
            symbol: Trading symbol (e.g., "RELIANCE-EQ")
            symbol_token: Symbol token from Angel One (use angelone_search_scrip to find)
            transaction_type: "BUY" or "SELL"
            quantity: Number of shares/lots
            order_type: "MARKET", "LIMIT", "STOPLOSS_LIMIT", "STOPLOSS_MARKET"
            price: Order price (required for LIMIT orders)
            exchange: "NSE" or "BSE" (default: NSE)
            product_type: "DELIVERY", "MARGIN", "INTRADAY", etc.
            variety: "NORMAL", "STOPLOSS", "AMO", etc.
            stoploss: Stop loss price (for stoploss orders)
            squareoff: Square off price (for bracket orders)
            disclosed_quantity: Disclosed quantity (optional)

        Returns:
            Order ID and status
        """
        try:
            _ensure_authenticated(auth, storage)

            order_id = client.place_order(
                symbol=symbol,
                symbol_token=symbol_token,
                transaction_type=transaction_type.upper(),
                quantity=quantity,
                order_type=order_type.upper(),
                price=price,
                exchange=exchange.upper(),
                product_type=product_type.upper(),
                variety=variety.upper(),
                stoploss=stoploss,
                squareoff=squareoff,
                disclosed_quantity=disclosed_quantity
            )

            return json.dumps({
                "success": True,
                "data": {
                    "order_id": order_id,
                    "symbol": symbol,
                    "transaction_type": transaction_type,
                    "quantity": quantity,
                    "order_type": order_type,
                    "exchange": exchange,
                    "message": f"Order placed successfully. Order ID: {order_id}"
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
                "error": {"code": e.code or "ORDER_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_modify_order(
        order_id: str,
        quantity: Optional[int] = None,
        price: Optional[float] = None,
        order_type: Optional[str] = None,
        stoploss: Optional[float] = None,
        disclosed_quantity: Optional[int] = None
    ) -> str:
        """Modify an existing pending order.

        Args:
            order_id: Order ID to modify
            quantity: New quantity (optional)
            price: New price (optional, for LIMIT orders)
            order_type: New order type (optional)
            stoploss: New stop loss (optional)
            disclosed_quantity: New disclosed quantity (optional)

        Returns:
            Modification status
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.modify_order(
                order_id=order_id,
                quantity=quantity,
                price=price,
                order_type=order_type.upper() if order_type else None,
                stoploss=stoploss,
                disclosed_quantity=disclosed_quantity
            )

            return json.dumps({
                "success": True,
                "data": {
                    "order_id": order_id,
                    "message": "Order modified successfully",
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
                "error": {"code": e.code or "MODIFY_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_cancel_order(order_id: str, variety: str = "NORMAL") -> str:
        """Cancel a pending order.

        Args:
            order_id: Order ID to cancel
            variety: Order variety (default: "NORMAL")

        Returns:
            Cancellation status
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.cancel_order(order_id, variety)

            return json.dumps({
                "success": True,
                "data": {
                    "order_id": order_id,
                    "message": "Order cancelled successfully",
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
                "error": {"code": e.code or "CANCEL_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_orders() -> str:
        """Get order book - list of all orders.

        Returns:
            List of all orders with their status
        """
        try:
            _ensure_authenticated(auth, storage)

            orders = client.get_order_book()

            return json.dumps({
                "success": True,
                "data": orders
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
                "error": {"code": e.code or "ORDERBOOK_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_order_details(order_id: str) -> str:
        """Get details of a specific order.

        Args:
            order_id: Order ID

        Returns:
            Detailed order information
        """
        try:
            _ensure_authenticated(auth, storage)

            details = client.get_individual_order_details(order_id)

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
                "error": {"code": e.code or "ORDER_DETAILS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_trades() -> str:
        """Get trade book - list of all executed trades.

        Returns:
            List of all executed trades
        """
        try:
            _ensure_authenticated(auth, storage)

            trades = client.get_trade_book()

            return json.dumps({
                "success": True,
                "data": trades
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
                "error": {"code": e.code or "TRADEBOOK_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })