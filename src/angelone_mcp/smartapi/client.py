"""SmartAPI client wrapper for Angel One trading operations."""

import sys
import os

# Add the SmartAPI library to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..', '..', '..', 'smartapi-python'))

from typing import Optional, List, Dict, Any
from logzero import logger
from .auth import AuthManager, AuthError


class SmartAPIError(Exception):
    """Error from SmartAPI operations."""
    def __init__(self, message: str, code: Optional[str] = None, details: Optional[dict] = None):
        super().__init__(message)
        self.code = code
        self.details = details or {}


class SmartAPIClient:
    """Wrapper for Angel One SmartAPI operations."""

    def __init__(self, auth_manager: AuthManager):
        """Initialize SmartAPI client.

        Args:
            auth_manager: Authentication manager instance
        """
        self.auth = auth_manager

    def _handle_response(self, response: dict, operation: str) -> dict:
        """Handle SmartAPI response.

        Args:
            response: API response dict
            operation: Operation name for error messages

        Returns:
            Response data

        Raises:
            SmartAPIError: If response indicates error
        """
        if not response:
            raise SmartAPIError(f"No response from {operation}")

        if response.get('status') is False:
            error_msg = response.get('message', 'Unknown error')
            error_code = response.get('error_type', 'UNKNOWN')
            raise SmartAPIError(
                message=error_msg,
                code=error_code,
                details=response.get('data', {})
            )

        return response.get('data', response)

    # ==================== Order Operations ====================

    def place_order(
        self,
        symbol: str,
        symbol_token: str,
        transaction_type: str,
        quantity: int,
        order_type: str,
        price: Optional[float] = None,
        exchange: str = "NSE",
        product_type: str = "DELIVERY",
        duration: str = "DAY",
        variety: str = "NORMAL",
        stoploss: Optional[float] = None,
        squareoff: Optional[float] = None,
        trailing_stoploss: Optional[float] = None,
        disclosed_quantity: Optional[int] = None
    ) -> str:
        """Place a trading order.

        Args:
            symbol: Trading symbol (e.g., "RELIANCE-EQ")
            symbol_token: Symbol token from Angel One
            transaction_type: "BUY" or "SELL"
            quantity: Number of shares
            order_type: "MARKET", "LIMIT", "STOPLOSS_LIMIT", "STOPLOSS_MARKET"
            price: Order price (required for LIMIT orders)
            exchange: "NSE" or "BSE"
            product_type: "DELIVERY", "INTRADAY", etc.
            duration: "DAY", "GTC", etc.
            variety: "NORMAL", "STOPLOSS", etc.
            stoploss: Stop loss price for stoploss orders
            squareoff: Square off price for bracket orders
            trailing_stoploss: Trailing stop loss for bracket orders
            disclosed_quantity: Disclosed quantity

        Returns:
            Order ID

        Raises:
            SmartAPIError: If order placement fails
        """
        client = self.auth.get_client()

        params = {
            "variety": variety,
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "transactiontype": transaction_type,
            "exchange": exchange,
            "ordertype": order_type,
            "producttype": product_type,
            "duration": duration,
            "quantity": str(quantity),
        }

        if price is not None:
            params["price"] = str(price)
        if stoploss is not None:
            params["stoploss"] = str(stoploss)
        if squareoff is not None:
            params["squareoff"] = str(squareoff)
        if trailing_stoploss is not None:
            params["trailingStopLoss"] = str(trailing_stoploss)
        if disclosed_quantity is not None:
            params["disclosedquantity"] = str(disclosed_quantity)

        try:
            result = client.placeOrder(params)
            if result:
                logger.info(f"Order placed successfully: {result}")
                return result
            raise SmartAPIError("Failed to place order - no order ID returned")
        except Exception as e:
            logger.error(f"Order placement failed: {e}")
            raise SmartAPIError(f"Failed to place order: {e}")

    def place_order_full_response(self, **kwargs) -> dict:
        """Place order and return full response.

        Same parameters as place_order.

        Returns:
            Full order response dict
        """
        client = self.auth.get_client()

        params = {
            "variety": kwargs.get("variety", "NORMAL"),
            "tradingsymbol": kwargs["symbol"],
            "symboltoken": kwargs["symbol_token"],
            "transactiontype": kwargs["transaction_type"],
            "exchange": kwargs.get("exchange", "NSE"),
            "ordertype": kwargs["order_type"],
            "producttype": kwargs.get("product_type", "DELIVERY"),
            "duration": kwargs.get("duration", "DAY"),
            "quantity": str(kwargs["quantity"]),
        }

        if "price" in kwargs:
            params["price"] = str(kwargs["price"])

        result = client.placeOrderFullResponse(params)
        return self._handle_response(result, "place_order")

    def modify_order(
        self,
        order_id: str,
        quantity: Optional[int] = None,
        price: Optional[float] = None,
        order_type: Optional[str] = None,
        stoploss: Optional[float] = None,
        trailing_stoploss: Optional[float] = None,
        disclosed_quantity: Optional[int] = None
    ) -> dict:
        """Modify an existing order.

        Args:
            order_id: Order ID to modify
            quantity: New quantity
            price: New price
            order_type: New order type
            stoploss: New stop loss
            trailing_stoploss: New trailing stop loss
            disclosed_quantity: New disclosed quantity

        Returns:
            Modification response
        """
        client = self.auth.get_client()

        params = {"orderid": order_id}

        if quantity is not None:
            params["quantity"] = str(quantity)
        if price is not None:
            params["price"] = str(price)
        if order_type is not None:
            params["ordertype"] = order_type
        if stoploss is not None:
            params["stoploss"] = str(stoploss)
        if trailing_stoploss is not None:
            params["trailingStopLoss"] = str(trailing_stoploss)
        if disclosed_quantity is not None:
            params["disclosedquantity"] = str(disclosed_quantity)

        result = client.modifyOrder(params)
        return self._handle_response(result, "modify_order")

    def cancel_order(self, order_id: str, variety: str = "NORMAL") -> dict:
        """Cancel a pending order.

        Args:
            order_id: Order ID to cancel
            variety: Order variety

        Returns:
            Cancellation response
        """
        client = self.auth.get_client()
        result = client.cancelOrder(order_id, variety)
        return self._handle_response(result, "cancel_order")

    def get_order_book(self) -> List[dict]:
        """Get order book.

        Returns:
            List of orders
        """
        client = self.auth.get_client()
        result = client.orderBook()
        return self._handle_response(result, "get_order_book")

    def get_trade_book(self) -> List[dict]:
        """Get trade book.

        Returns:
            List of trades
        """
        client = self.auth.get_client()
        result = client.tradeBook()
        return self._handle_response(result, "get_trade_book")

    def get_individual_order_details(self, order_id: str) -> dict:
        """Get details of a specific order.

        Args:
            order_id: Order ID

        Returns:
            Order details
        """
        client = self.auth.get_client()
        result = client.individual_order_details(order_id)
        return self._handle_response(result, "get_order_details")

    # ==================== Portfolio Operations ====================

    def get_positions(self) -> List[dict]:
        """Get current open positions.

        Returns:
            List of positions
        """
        client = self.auth.get_client()
        result = client.position()
        return self._handle_response(result, "get_positions")

    def get_holdings(self) -> List[dict]:
        """Get long-term holdings.

        Returns:
            List of holdings
        """
        client = self.auth.get_client()
        result = client.holding()
        return self._handle_response(result, "get_holdings")

    def get_all_holdings(self) -> List[dict]:
        """Get all holdings (including multiple segments).

        Returns:
            List of all holdings
        """
        client = self.auth.get_client()
        result = client.allholding()
        return self._handle_response(result, "get_all_holdings")

    def get_rms_limit(self) -> dict:
        """Get RMS (Risk Management System) limit.

        Returns:
            RMS limit details
        """
        client = self.auth.get_client()
        result = client.rmsLimit()
        return self._handle_response(result, "get_rms_limit")

    def convert_position(
        self,
        symbol: str,
        symbol_token: str,
        transaction_type: str,
        position_type: str,
        quantity: int,
        exchange: str = "NSE",
        product_type_old: str = "DELIVERY",
        product_type_new: str = "MARGIN"
    ) -> dict:
        """Convert position from one product type to another.

        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
            transaction_type: "BUY" or "SELL"
            position_type: "DAY" or "OVERNIGHT"
            quantity: Quantity to convert
            exchange: Exchange
            product_type_old: Current product type
            product_type_new: New product type

        Returns:
            Conversion response
        """
        client = self.auth.get_client()

        params = {
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "transactiontype": transaction_type,
            "positiontype": position_type,
            "quantity": str(quantity),
            "exchange": exchange,
            "producttypeold": product_type_old,
            "producttypenew": product_type_new,
        }

        result = client.convertPosition(params)
        return self._handle_response(result, "convert_position")

    # ==================== Market Data Operations ====================

    def get_quote(self, symbol: str, symbol_token: str, exchange: str = "NSE") -> dict:
        """Get live quote for a symbol.

        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
            exchange: Exchange

        Returns:
            Quote data
        """
        client = self.auth.get_client()
        result = client.ltpData(exchange, symbol, symbol_token)
        return self._handle_response(result, "get_quote")

    def get_candle_data(
        self,
        symbol_token: str,
        exchange: str,
        interval: str,
        from_date: str,
        to_date: str
    ) -> List[dict]:
        """Get historical candle data.

        Args:
            symbol_token: Symbol token
            exchange: Exchange
            interval: "ONE_MINUTE", "FIVE_MINUTE", etc.
            from_date: Start date (format: "YYYY-MM-DD HH:MM")
            to_date: End date (format: "YYYY-MM-DD HH:MM")

        Returns:
            List of candles
        """
        client = self.auth.get_client()

        params = {
            "exchange": exchange,
            "symboltoken": symbol_token,
            "interval": interval,
            "fromdate": from_date,
            "todate": to_date,
        }

        result = client.getCandleData(params)
        return self._handle_response(result, "get_candle_data")

    def search_scrip(self, exchange: str, search_term: str) -> List[dict]:
        """Search for a script/symbol.

        Args:
            exchange: Exchange ("NSE" or "BSE")
            search_term: Search term for symbol

        Returns:
            List of matching symbols
        """
        client = self.auth.get_client()
        result = client.searchScrip(exchange, search_term)
        return self._handle_response(result, "search_scrip")

    def get_market_data(self, mode: str, exchange_tokens: dict) -> dict:
        """Get market data for multiple symbols.

        Args:
            mode: Data mode
            exchange_tokens: Dict mapping exchange type to token list

        Returns:
            Market data
        """
        client = self.auth.get_client()
        result = client.getMarketData(mode, exchange_tokens)
        return self._handle_response(result, "get_market_data")

    # ==================== GTT Operations ====================

    def create_gtt_order(
        self,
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
        """Create a GTT (Good Till Triggered) order.

        Args:
            symbol: Trading symbol
            symbol_token: Symbol token
            exchange: Exchange
            product_type: Product type
            transaction_type: "BUY" or "SELL"
            price: Limit price after trigger
            quantity: Quantity
            trigger_price: Trigger price
            time_period: Validity in days
            disclosed_quantity: Disclosed quantity

        Returns:
            GTT rule ID
        """
        client = self.auth.get_client()

        params = {
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "exchange": exchange,
            "producttype": product_type,
            "transactiontype": transaction_type,
            "price": price,
            "qty": quantity,
            "triggerprice": trigger_price,
            "timeperiod": time_period,
        }

        if disclosed_quantity is not None:
            params["disclosedqty"] = disclosed_quantity

        result = client.gttCreateRule(params)
        return result

    def modify_gtt_order(
        self,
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
        """Modify a GTT order.

        Args:
            gtt_id: GTT rule ID
            symbol: Trading symbol
            symbol_token: Symbol token
            exchange: Exchange
            product_type: Product type
            transaction_type: "BUY" or "SELL"
            price: Limit price
            quantity: Quantity
            trigger_price: Trigger price
            time_period: Validity in days

        Returns:
            GTT rule ID
        """
        client = self.auth.get_client()

        params = {
            "id": gtt_id,
            "tradingsymbol": symbol,
            "symboltoken": symbol_token,
            "exchange": exchange,
            "producttype": product_type,
            "transactiontype": transaction_type,
            "price": price,
            "qty": quantity,
            "triggerprice": trigger_price,
            "timeperiod": time_period,
        }

        result = client.gttModifyRule(params)
        return result

    def cancel_gtt_order(self, gtt_id: str, symbol_token: str, exchange: str) -> dict:
        """Cancel a GTT order.

        Args:
            gtt_id: GTT rule ID
            symbol_token: Symbol token
            exchange: Exchange

        Returns:
            Cancellation response
        """
        client = self.auth.get_client()

        params = {
            "id": gtt_id,
            "symboltoken": symbol_token,
            "exchange": exchange,
        }

        result = client.gttCancelRule(params)
        return self._handle_response(result, "cancel_gtt")

    def get_gtt_orders(self, status: List[str] = None, page: int = 1, count: int = 10) -> dict:
        """Get list of GTT orders.

        Args:
            status: List of statuses to filter ["FORALL", "CANCELLED", "ACTIVE", etc.]
            page: Page number
            count: Items per page

        Returns:
            GTT orders list
        """
        if status is None:
            status = ["FORALL"]

        client = self.auth.get_client()
        result = client.gttLists(status, page, count)
        return self._handle_response(result, "get_gtt_orders")

    def get_gtt_details(self, gtt_id: str) -> dict:
        """Get GTT order details.

        Args:
            gtt_id: GTT rule ID

        Returns:
            GTT details
        """
        client = self.auth.get_client()
        result = client.gttDetails(gtt_id)
        return self._handle_response(result, "get_gtt_details")

    # ==================== Additional Market Data Operations ====================

    def get_option_greek(self, name: str, expiry_date: str) -> dict:
        """Get option greeks.

        Args:
            name: Option symbol name
            expiry_date: Expiry date (format: "DDMMMYYYY")

        Returns:
            Option greeks data
        """
        client = self.auth.get_client()
        params = {"name": name, "expirydate": expiry_date}
        result = client.optionGreek(params)
        return self._handle_response(result, "get_option_greek")

    def get_gainers_losers(self, data_type: str, expiry_type: str = "NEAR") -> dict:
        """Get gainers and losers data.

        Args:
            data_type: "PercOIGainers", "PercOILosers", etc.
            expiry_type: "NEAR", "NEXT", "FAR"

        Returns:
            Gainers/losers data
        """
        client = self.auth.get_client()
        params = {"datatype": data_type, "expirytype": expiry_type}
        result = client.gainersLosers(params)
        return self._handle_response(result, "get_gainers_losers")

    def get_put_call_ratio(self) -> dict:
        """Get put-call ratio.

        Returns:
            Put-call ratio data
        """
        client = self.auth.get_client()
        result = client.putCallRatio()
        return self._handle_response(result, "get_put_call_ratio")

    def get_oi_buildup(self, expiry_type: str, data_type: str) -> dict:
        """Get open interest buildup data.

        Args:
            expiry_type: "NEAR", "NEXT", "FAR"
            data_type: "Long Built Up", "Short Built Up", etc.

        Returns:
            OI buildup data
        """
        client = self.auth.get_client()
        params = {"expirytype": expiry_type, "datatype": data_type}
        result = client.oIBuildup(params)
        return self._handle_response(result, "get_oi_buildup")