import { McpServer } from "@modelcontextprotocol/sdk/server/mcp.js";
import { loadConfig } from "./config.js";
import { SmartApiClient } from "./broker/smartApiClient.js";
import { registerTools } from "./tools/registerTools.js";
import { startStdio } from "./transports/stdio.js";
import { startHttp } from "./transports/http.js";

async function main(): Promise<void> {
  const config = loadConfig();

  const server = new McpServer({
    name: "broker-mcp-node",
    version: "0.1.0",
  });

  const client = new SmartApiClient({
    baseUrl: config.brokerBaseUrl,
    timeoutMs: config.brokerTimeoutMs,
    initialCredentials: config.envCredentials,
  });

  registerTools(server, client);

  if (config.transport === "stdio") {
    await startStdio(server);
    return;
  }

  await startHttp(server, {
    host: config.host,
    port: config.port,
    apiKey: config.mcpApiKey,
  });

  console.log(`broker-mcp-node listening on http://${config.host}:${config.port}/mcp`);
}

main().catch((error) => {
  console.error("Failed to start broker-mcp-node:", error);
  process.exit(1);
});
