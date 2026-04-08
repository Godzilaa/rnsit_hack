import { z } from "zod";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { SmartApiClient } from "../broker/smartApiClient.js";
import type { BrokerToolResult } from "../types.js";

function toolText(result: BrokerToolResult) {
  return {
    content: [
      {
        type: "text" as const,
        text: JSON.stringify(result, null, 2),
      },
    ],
    isError: !result.success,
  };
}

export function registerTools(server: McpServer, client: SmartApiClient): void {
  server.registerTool(
    "broker_set_credentials",
    {
      description: "Set broker credentials in runtime memory for this server process.",
      inputSchema: {
        apiKey: z.string().min(1),
        clientCode: z.string().min(1),
        password: z.string().min(1),
        totp: z.string().optional(),
      },
    },
    async ({ apiKey, clientCode, password, totp }) => {
      return toolText(client.setRuntimeCredentials({ apiKey, clientCode, password, totp }));
    }
  );

  server.registerTool(
    "broker_check_connection",
    { description: "Authenticate and verify current broker connection status." },
    async () => toolText(await client.checkConnection())
  );

  server.registerTool("broker_authenticate", { description: "Alias of broker_check_connection." }, async () => {
    return toolText(await client.checkConnection());
  });

  server.registerTool("broker_logout", { description: "Logout and clear broker session." }, async () => {
    return toolText(await client.logout());
  });

  server.registerTool(
    "broker_place_order",
    {
      description: "Place an order with the broker.",
      inputSchema: {
        variety: z.string().default("NORMAL"),
        tradingsymbol: z.string().min(1),
        symboltoken: z.string().min(1),
        transactiontype: z.enum(["BUY", "SELL"]),
        exchange: z.string().default("NSE"),
        ordertype: z.string().default("MARKET"),
        producttype: z.string().default("DELIVERY"),
        duration: z.string().default("DAY"),
        quantity: z.union([z.string(), z.number()]),
        price: z.union([z.string(), z.number()]).optional(),
      },
    },
    async (args) => toolText(await client.placeOrder(args as Record<string, unknown>))
  );

  server.registerTool(
    "broker_modify_order",
    {
      description: "Modify an existing order.",
      inputSchema: {
        orderid: z.string().min(1),
        quantity: z.union([z.string(), z.number()]).optional(),
        price: z.union([z.string(), z.number()]).optional(),
        ordertype: z.string().optional(),
      },
    },
    async (args) => toolText(await client.modifyOrder(args as Record<string, unknown>))
  );

  server.registerTool(
    "broker_cancel_order",
    {
      description: "Cancel an open order.",
      inputSchema: {
        orderid: z.string().min(1),
        variety: z.string().default("NORMAL"),
      },
    },
    async (args) => toolText(await client.cancelOrder(args as Record<string, unknown>))
  );

  server.registerTool("broker_get_orders", { description: "Fetch order book." }, async () => {
    return toolText(await client.getOrders());
  });

  server.registerTool("broker_get_positions", { description: "Fetch open positions." }, async () => {
    return toolText(await client.getPositions());
  });

  server.registerTool("broker_get_holdings", { description: "Fetch holdings." }, async () => {
    return toolText(await client.getHoldings());
  });

  server.registerTool(
    "broker_get_quote",
    {
      description: "Get LTP quote for a symbol token.",
      inputSchema: {
        exchange: z.string().default("NSE"),
        tradingsymbol: z.string().min(1),
        symboltoken: z.string().min(1),
      },
    },
    async (args) =>
      toolText(
        await client.getQuote({
          exchange: args.exchange,
          tradingsymbol: args.tradingsymbol,
          symboltoken: args.symboltoken,
        })
      )
  );

  server.registerTool(
    "broker_get_candles",
    {
      description: "Fetch historical candle data.",
      inputSchema: {
        exchange: z.string().default("NSE"),
        symboltoken: z.string().min(1),
        interval: z.string().min(1),
        fromdate: z.string().min(1),
        todate: z.string().min(1),
      },
    },
    async (args) =>
      toolText(
        await client.getCandles({
          exchange: args.exchange,
          symboltoken: args.symboltoken,
          interval: args.interval,
          fromdate: args.fromdate,
          todate: args.todate,
        })
      )
  );

  server.registerTool(
    "broker_place_gtt",
    {
      description: "Place a GTT rule. Payload mirrors broker GTT schema.",
      inputSchema: {
        tradingsymbol: z.string().min(1),
        symboltoken: z.string().min(1),
        exchange: z.string().default("NSE"),
        producttype: z.string(),
        transactiontype: z.enum(["BUY", "SELL"]),
        price: z.number(),
        qty: z.number(),
        triggerprice: z.number(),
        timeperiod: z.number().int().positive().default(365),
      },
    },
    async (args) => toolText(await client.placeGtt(args as Record<string, unknown>))
  );

  server.registerTool(
    "broker_get_gtt_orders",
    {
      description: "Get GTT rule list.",
      inputSchema: {
        status: z.array(z.string()).default(["FORALL"]),
        page: z.number().int().positive().default(1),
        count: z.number().int().positive().default(20),
      },
    },
    async (args) => toolText(await client.getGttOrders(args as Record<string, unknown>))
  );

  server.registerTool(
    "broker_cancel_gtt",
    {
      description: "Cancel a GTT rule.",
      inputSchema: {
        id: z.string().min(1),
        symboltoken: z.string().optional(),
        exchange: z.string().optional(),
      },
    },
    async (args) => toolText(await client.cancelGtt(args as Record<string, unknown>))
  );
}
