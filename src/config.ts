import "dotenv/config";
import { z } from "zod";
import type { AppConfig, BrokerCredentials, TransportMode } from "./types.js";

const envSchema = z.object({
  TRANSPORT: z.enum(["stdio", "http"]).default("http"),
  PORT: z
    .string()
    .default("3001")
    .transform((v) => Number(v))
    .pipe(z.number().int().positive()),
  HOST: z.string().default("0.0.0.0"),
  MCP_API_KEY: z.string().optional(),
  BROKER_API_KEY: z.string().optional(),
  BROKER_CLIENT_CODE: z.string().optional(),
  BROKER_PASSWORD: z.string().optional(),
  BROKER_TOTP: z.string().optional(),
  BROKER_BASE_URL: z.string().default("https://apiconnect.angelone.in"),
  BROKER_TIMEOUT_MS: z
    .string()
    .default("12000")
    .transform((v) => Number(v))
    .pipe(z.number().int().positive()),
});

export function loadConfig(): AppConfig {
  const env = envSchema.parse(process.env);

  const hasEnvCreds =
    !!env.BROKER_API_KEY && !!env.BROKER_CLIENT_CODE && !!env.BROKER_PASSWORD;

  const envCredentials: BrokerCredentials | undefined = hasEnvCreds
    ? {
        apiKey: env.BROKER_API_KEY!,
        clientCode: env.BROKER_CLIENT_CODE!,
        password: env.BROKER_PASSWORD!,
        totp: env.BROKER_TOTP,
      }
    : undefined;

  return {
    transport: env.TRANSPORT as TransportMode,
    port: env.PORT,
    host: env.HOST,
    mcpApiKey: env.MCP_API_KEY,
    brokerBaseUrl: env.BROKER_BASE_URL,
    brokerTimeoutMs: env.BROKER_TIMEOUT_MS,
    envCredentials,
  };
}
