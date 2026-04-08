export type TransportMode = "stdio" | "http";

export interface AppConfig {
  transport: TransportMode;
  port: number;
  host: string;
  mcpApiKey?: string;
  brokerBaseUrl: string;
  brokerTimeoutMs: number;
  envCredentials?: BrokerCredentials;
}

export interface BrokerCredentials {
  apiKey: string;
  clientCode: string;
  password: string;
  totp?: string;
}

export interface BrokerSession {
  accessToken: string;
  refreshToken?: string;
  feedToken?: string;
}

export interface BrokerToolResult {
  success: boolean;
  data?: unknown;
  error?: {
    code: string;
    message: string;
    details?: unknown;
  };
}
