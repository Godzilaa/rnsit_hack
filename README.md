# broker-mcp-node

Clean, hostable Node.js MCP server for broker workflows.

## Features

- MCP tools for admin, orders, portfolio, market data, and GTT
- Dual transport support:
  - `http` for hosted deployment
  - `stdio` for local MCP clients
- Runtime credential setup tool (`broker_set_credentials`)
- Optional API key guard for HTTP endpoint

## Quick Start

```bash
cd /home/godzilaa/rnsit/broker-mcp-node
cp .env.example .env
npm install
npm run dev
```

Default server endpoint (HTTP mode):

- `POST/GET /mcp`
- `GET /health`

## Configuration

Set values in `.env`:

- `TRANSPORT=http|stdio`
- `HOST=0.0.0.0`
- `PORT=3001`
- `MCP_API_KEY=` optional shared key via `x-api-key`
- `BROKER_API_KEY=`
- `BROKER_CLIENT_CODE=`
- `BROKER_PASSWORD=`
- `BROKER_TOTP=` optional
- `BROKER_BASE_URL=https://apiconnect.angelone.in`
- `BROKER_TIMEOUT_MS=12000`

You can also set credentials at runtime using the tool `broker_set_credentials`.

## MCP Client Config

### HTTP transport

```json
{
  "mcpServers": {
    "broker": {
      "url": "http://localhost:3001/mcp",
      "headers": {
        "x-api-key": "your-optional-api-key"
      }
    }
  }
}
```

### stdio transport

```json
{
  "mcpServers": {
    "broker": {
      "command": "node",
      "args": ["dist/server.js"],
      "env": {
        "TRANSPORT": "stdio"
      }
    }
  }
}
```

## Build and Run

```bash
npm run build
npm start
```

## Available Tools

- `broker_set_credentials`
- `broker_check_connection`
- `broker_authenticate`
- `broker_logout`
- `broker_place_order`
- `broker_modify_order`
- `broker_cancel_order`
- `broker_get_orders`
- `broker_get_positions`
- `broker_get_holdings`
- `broker_get_quote`
- `broker_get_candles`
- `broker_place_gtt`
- `broker_get_gtt_orders`
- `broker_cancel_gtt`

## Notes

- This server is stateless across restarts unless env credentials are provided.
- For production, place this behind HTTPS and set `MCP_API_KEY`.
