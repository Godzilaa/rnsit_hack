import express from "express";
import { randomUUID } from "node:crypto";
import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { createMcpExpressApp } from "@modelcontextprotocol/sdk/server/express.js";
import { StreamableHTTPServerTransport } from "@modelcontextprotocol/sdk/server/streamableHttp.js";

export async function startHttp(server: McpServer, options: {
  host: string;
  port: number;
  apiKey?: string;
}): Promise<void> {
  const app = createMcpExpressApp({ host: options.host });
  app.use(express.json({ limit: "1mb" }));

  app.get("/health", (_req, res) => {
    res.status(200).json({ ok: true, service: "broker-mcp-node" });
  });

  const transports = new Map<string, StreamableHTTPServerTransport>();

  app.all("/mcp", async (req, res) => {
    try {
      if (options.apiKey) {
        const key = req.header("x-api-key") || "";
        if (key !== options.apiKey) {
          res.status(401).json({ error: "Unauthorized" });
          return;
        }
      }

      const sessionId = req.header("mcp-session-id") || undefined;
      let transport: StreamableHTTPServerTransport;

      if (sessionId && transports.has(sessionId)) {
        transport = transports.get(sessionId)!;
      } else {
        transport = new StreamableHTTPServerTransport({
          sessionIdGenerator: () => randomUUID(),
          onsessioninitialized: (id) => {
            transports.set(id, transport);
          },
        });

        transport.onclose = () => {
          const id = transport.sessionId;
          if (id) {
            transports.delete(id);
          }
        };

        await server.connect(transport);
      }

      await transport.handleRequest(req, res, req.body);
    } catch (error) {
      const message = error instanceof Error ? error.message : "Unknown transport error";
      if (!res.headersSent) {
        res.status(500).json({ error: message });
      }
    }
  });

  await new Promise<void>((resolve) => {
    app.listen(options.port, options.host, () => resolve());
  });
}
