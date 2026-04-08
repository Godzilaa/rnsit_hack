"""Response formatting utilities."""

from typing import Any, Dict, List
import json


def format_order_response(order_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format order response for better readability.

    Args:
        order_data: Raw order data from API

    Returns:
        Formatted order data
    """
    formatted = {
        "order_id": order_data.get("orderid"),
        "symbol": order_data.get("tradingsymbol"),
        "exchange": order_data.get("exchange"),
        "transaction_type": order_data.get("transactiontype"),
        "order_type": order_data.get("ordertype"),
        "quantity": order_data.get("quantity"),
        "price": order_data.get("price"),
        "status": order_data.get("status"),
        "product_type": order_data.get("producttype"),
    }

    # Add optional fields if present
    optional_fields = [
        "averageprice", "triggerprice", "stoploss", "squareoff",
        "trailingstoploss", "disclosedquantity", "variety"
    ]
    for field in optional_fields:
        if field in order_data:
            formatted[field] = order_data[field]

    return formatted


def format_position_response(position_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format position response for better readability.

    Args:
        position_data: Raw position data from API

    Returns:
        Formatted position data
    """
    return {
        "symbol": position_data.get("tradingsymbol"),
        "exchange": position_data.get("exchange"),
        "product_type": position_data.get("producttype"),
        "quantity": position_data.get("netqty"),
        "average_price": position_data.get("avgnetprice"),
        "ltp": position_data.get("ltp"),
        "pnl": position_data.get("pnl"),
        "day_pnl": position_data.get("daypnl"),
        "buy_quantity": position_data.get("buyqty"),
        "sell_quantity": position_data.get("sellqty"),
        "buy_price": position_data.get("buyavgprice"),
        "sell_price": position_data.get("sellavgprice"),
    }


def format_holding_response(holding_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format holding response for better readability.

    Args:
        holding_data: Raw holding data from API

    Returns:
        Formatted holding data
    """
    return {
        "symbol": holding_data.get("tradingsymbol"),
        "exchange": holding_data.get("exchange"),
        "quantity": holding_data.get("quantity"),
        "average_price": holding_data.get("averageprice"),
        "ltp": holding_data.get("ltp"),
        "pnl": holding_data.get("pnl"),
        "day_pnl": holding_data.get("daypnl"),
        "isin": holding_data.get("isin"),
    }


def format_quote_response(quote_data: Dict[str, Any]) -> Dict[str, Any]:
    """Format quote response for better readability.

    Args:
        quote_data: Raw quote data from API

    Returns:
        Formatted quote data
    """
    return {
        "symbol": quote_data.get("tradingSymbol"),
        "token": quote_data.get("symbolToken"),
        "exchange": quote_data.get("exchange"),
        "ltp": quote_data.get("ltp"),
        "close": quote_data.get("close"),
        "open": quote_data.get("open"),
        "high": quote_data.get("high"),
        "low": quote_data.get("low"),
        "volume": quote_data.get("volume"),
        "bid_price": quote_data.get("bidprice"),
        "ask_price": quote_data.get("askprice"),
        "bid_qty": quote_data.get("bidQty"),
        "ask_qty": quote_data.get("askQty"),
    }


def calculate_pnl_summary(positions: List[Dict[str, Any]]) -> Dict[str, Any]:
    """Calculate P&L summary from positions.

    Args:
        positions: List of position data

    Returns:
        P&L summary
    """
    total_pnl = 0.0
    day_pnl = 0.0
    position_count = 0

    for pos in positions:
        pnl = float(pos.get("pnl", 0) or 0)
        day = float(pos.get("daypnl", 0) or 0)
        total_pnl += pnl
        day_pnl += day
        position_count += 1

    return {
        "total_pnl": round(total_pnl, 2),
        "day_pnl": round(day_pnl, 2),
        "position_count": position_count,
    }


def safe_json_parse(data: Any) -> Any:
    """Safely parse JSON data.

    Args:
        data: Data to parse

    Returns:
        Parsed JSON or original data
    """
    if isinstance(data, str):
        try:
            return json.loads(data)
        except json.JSONDecodeError:
            return data
    return data