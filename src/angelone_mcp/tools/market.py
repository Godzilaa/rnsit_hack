"""Market data tools for Angel One MCP - quotes, candles, search."""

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


def register_market_tools(mcp: FastMCP, auth: AuthManager, client: SmartAPIClient, storage: CredentialStorage):
    """Register market data tools with the MCP server.

    Args:
        mcp: FastMCP server instance
        auth: Authentication manager
        client: SmartAPI client
        storage: Credential storage
    """

    @mcp.tool()
    def angelone_get_quote(symbol: str, symbol_token: str, exchange: str = "NSE") -> str:
        """Get live quote for a symbol.

        Fetches current market price and other trading details.

        Args:
            symbol: Trading symbol (e.g., "RELIANCE-EQ")
            symbol_token: Symbol token from Angel One
            exchange: Exchange ("NSE" or "BSE")

        Returns:
            Live quote data including LTP, bid/ask, volumes
        """
        try:
            _ensure_authenticated(auth, storage)

            quote = client.get_quote(
                symbol=symbol,
                symbol_token=symbol_token,
                exchange=exchange.upper()
            )

            return json.dumps({
                "success": True,
                "data": quote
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
                "error": {"code": e.code or "QUOTE_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_candles(
        symbol_token: str,
        exchange: str,
        interval: str,
        from_date: str,
        to_date: str
    ) -> str:
        """Get historical candle data for a symbol.

        Args:
            symbol_token: Symbol token from Angel One
            exchange: Exchange ("NSE" or "BSE")
            interval: Candle interval - "ONE_MINUTE", "FIVE_MINUTE", "FIFTEEN_MINUTE",
                      "THIRTY_MINUTE", "SIXTY_MINUTE", "ONE_DAY"
            from_date: Start date (format: "YYYY-MM-DD HH:MM")
            to_date: End date (format: "YYYY-MM-DD HH:MM")

        Returns:
            List of candles with OHLCV data
        """
        try:
            _ensure_authenticated(auth, storage)

            candles = client.get_candle_data(
                symbol_token=symbol_token,
                exchange=exchange.upper(),
                interval=interval.upper(),
                from_date=from_date,
                to_date=to_date
            )

            return json.dumps({
                "success": True,
                "data": candles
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
                "error": {"code": e.code or "CANDLES_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_search_scrip(exchange: str, search_term: str) -> str:
        """Search for a symbol/script.

        Use this to find symbol tokens for placing orders.

        Args:
            exchange: Exchange to search ("NSE" or "BSE")
            search_term: Symbol or company name to search

        Returns:
            List of matching symbols with their tokens
        """
        try:
            _ensure_authenticated(auth, storage)

            results = client.search_scrip(
                exchange=exchange.upper(),
                search_term=search_term
            )

            return json.dumps({
                "success": True,
                "data": results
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
                "error": {"code": e.code or "SEARCH_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_market_data(mode: str, exchange_tokens: dict) -> str:
        """Get market data for multiple symbols.

        Args:
            mode: Data mode ("quote", "ohlc", etc.)
            exchange_tokens: Dict mapping exchange type to list of tokens
                           Example: {"exchangeType": 1, "tokens": ["26009", "1594"]}

        Returns:
            Market data for requested symbols
        """
        try:
            _ensure_authenticated(auth, storage)

            data = client.get_market_data(mode=mode, exchange_tokens=exchange_tokens)

            return json.dumps({
                "success": True,
                "data": data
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
                "error": {"code": e.code or "MARKET_DATA_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_option_greek(name: str, expiry_date: str) -> str:
        """Get option greeks (Delta, Gamma, Theta, Vega, Rho).

        Args:
            name: Option symbol name
            expiry_date: Expiry date (format: "DDMMMYYYY", e.g., "25JAN2024")

        Returns:
            Option greeks data
        """
        try:
            _ensure_authenticated(auth, storage)

            greeks = client.get_option_greek(name=name, expiry_date=expiry_date)

            return json.dumps({
                "success": True,
                "data": greeks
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
                "error": {"code": e.code or "GREEKS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_gainers_losers(data_type: str = "PercOIGainers", expiry_type: str = "NEAR") -> str:
        """Get market gainers and losers.

        Args:
            data_type: Type of data - "PercOIGainers", "PercOILosers", etc.
            expiry_type: Expiry type - "NEAR", "NEXT", "FAR"

        Returns:
            Gainers/losers data
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.get_gainers_losers(
                data_type=data_type,
                expiry_type=expiry_type
            )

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
                "error": {"code": e.code or "GAINERS_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_put_call_ratio() -> str:
        """Get put-call ratio for market sentiment.

        Returns:
            Put-call ratio data
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.get_put_call_ratio()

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
                "error": {"code": e.code or "PCR_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })

    @mcp.tool()
    def angelone_get_oi_buildup(expiry_type: str, data_type: str) -> str:
        """Get open interest buildup data.

        Args:
            expiry_type: Expiry type - "NEAR", "NEXT", "FAR"
            data_type: Buildup type - "Long Built Up", "Short Built Up", etc.

        Returns:
            OI buildup data
        """
        try:
            _ensure_authenticated(auth, storage)

            result = client.get_oi_buildup(
                expiry_type=expiry_type,
                data_type=data_type
            )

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
                "error": {"code": e.code or "OI_ERROR", "message": str(e), "details": e.details}
            })
        except Exception as e:
            return json.dumps({
                "success": False,
                "error": {"code": "ERROR", "message": str(e)}
            })