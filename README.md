# Angel One MCP Server

An MCP (Model Context Protocol) server that exposes Angel One SmartAPI trading capabilities as tools for AI assistants.

## Features

- **Trading Tools**: Place, modify, cancel orders
- **Portfolio Tools**: View positions, holdings, P&L
- **Market Data Tools**: Get quotes, historical candles
- **GTT Tools**: Good Till Triggered orders
- **Secure Auth**: Encrypted credential storage with keyring support

## Installation

```bash
pip install angelone-mcp
```

## Configuration

### First-Time Setup

1. Get your API Key from [Angel One SmartAPI Portal](https://smartapi.angelone.in/)
2. Have your Client Code and Password ready
3. Optionally, set up TOTP secret for auto-OTP generation

### Running the Server

```bash
angelone-mcp
```

### MCP Client Integration

Add to your MCP client config (e.g., Claude Desktop):

```json
{
  "mcpServers": {
    "angelone": {
      "command": "angelone-mcp",
      "args": []
    }
  }
}
```

## Tools

### Admin Tools
- `angelone_setup_credentials` - Configure API access
- `angelone_check_connection` - Verify auth status

### Order Tools
- `angelone_place_order` - Place buy/sell order
- `angelone_modify_order` - Modify existing order
- `angelone_cancel_order` - Cancel pending order
- `angelone_get_orders` - List orders

### Portfolio Tools
- `angelone_get_positions` - Current open positions
- `angelone_get_holdings` - Long-term holdings
- `angelone_get_pnl` - P&L summary

### Market Data Tools
- `angelone_get_quote` - Live quote for symbol
- `angelone_get_candles` - Historical candles

### GTT Tools
- `angelone_place_gtt` - Good Till Triggered order
- `angelone_get_gtt_orders` - List GTT orders
- `angelone_cancel_gtt` - Cancel GTT order

## Security

- Credentials stored encrypted locally using OS keyring
- Never transmitted except to Angel One servers
- Session tokens auto-refresh on expiry

## License

MIT