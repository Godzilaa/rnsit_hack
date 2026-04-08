import type { BrokerCredentials, BrokerSession, BrokerToolResult } from "../types.js";

const ROUTES = {
  login: "/rest/auth/angelbroking/user/v1/loginByPassword",
  logout: "/rest/secure/angelbroking/user/v1/logout",
  profile: "/rest/secure/angelbroking/user/v1/getProfile",
  placeOrder: "/rest/secure/angelbroking/order/v1/placeOrder",
  modifyOrder: "/rest/secure/angelbroking/order/v1/modifyOrder",
  cancelOrder: "/rest/secure/angelbroking/order/v1/cancelOrder",
  orderBook: "/rest/secure/angelbroking/order/v1/getOrderBook",
  positions: "/rest/secure/angelbroking/order/v1/getPosition",
  holdings: "/rest/secure/angelbroking/portfolio/v1/getHolding",
  ltpData: "/rest/secure/angelbroking/order/v1/getLtpData",
  candleData: "/rest/secure/angelbroking/historical/v1/getCandleData",
  gttCreate: "/gtt-service/rest/secure/angelbroking/gtt/v1/createRule",
  gttCancel: "/gtt-service/rest/secure/angelbroking/gtt/v1/cancelRule",
  gttList: "/rest/secure/angelbroking/gtt/v1/ruleList",
} as const;

export class SmartApiClient {
  private readonly baseUrl: string;
  private readonly timeoutMs: number;
  private runtimeCredentials?: BrokerCredentials;
  private session?: BrokerSession;

  constructor(opts: {
    baseUrl: string;
    timeoutMs: number;
    initialCredentials?: BrokerCredentials;
  }) {
    this.baseUrl = opts.baseUrl.replace(/\/$/, "");
    this.timeoutMs = opts.timeoutMs;
    this.runtimeCredentials = opts.initialCredentials;
  }

  setRuntimeCredentials(credentials: BrokerCredentials): BrokerToolResult {
    this.runtimeCredentials = credentials;
    this.session = undefined;
    return {
      success: true,
      data: { message: "Credentials updated in memory for this server instance." },
    };
  }

  private get credentials(): BrokerCredentials {
    if (!this.runtimeCredentials) {
      throw new Error(
        "Broker credentials are not configured. Set env vars or call broker_set_credentials first."
      );
    }
    return this.runtimeCredentials;
  }

  private buildHeaders(includeAuth = false): Record<string, string> {
    const creds = this.credentials;
    const headers: Record<string, string> = {
      "Content-Type": "application/json",
      Accept: "application/json",
      "X-PrivateKey": creds.apiKey,
      "X-UserType": "USER",
      "X-SourceID": "WEB",
      "X-ClientLocalIP": "127.0.0.1",
      "X-ClientPublicIP": "127.0.0.1",
      "X-MACAddress": "00:00:00:00:00:00",
    };

    if (includeAuth && this.session?.accessToken) {
      headers.Authorization = `Bearer ${this.session.accessToken}`;
    }

    return headers;
  }

  private async request(path: string, options: RequestInit): Promise<any> {
    const controller = new AbortController();
    const timer = setTimeout(() => controller.abort(), this.timeoutMs);

    try {
      const response = await fetch(`${this.baseUrl}${path}`, {
        ...options,
        signal: controller.signal,
      });

      const rawText = await response.text();
      let payload: any = undefined;
      try {
        payload = rawText ? JSON.parse(rawText) : undefined;
      } catch {
        payload = { status: false, message: rawText || "Non-JSON response" };
      }

      if (!response.ok) {
        throw new Error(payload?.message || `HTTP ${response.status}`);
      }

      if (payload?.status === false) {
        throw new Error(payload?.message || "Broker API returned status=false");
      }

      return payload;
    } finally {
      clearTimeout(timer);
    }
  }

  private async ensureSession(): Promise<void> {
    if (this.session?.accessToken) {
      return;
    }
    await this.login();
  }

  async login(): Promise<BrokerToolResult> {
    try {
      const creds = this.credentials;
      const payload = await this.request(ROUTES.login, {
        method: "POST",
        headers: this.buildHeaders(false),
        body: JSON.stringify({
          clientcode: creds.clientCode,
          password: creds.password,
          totp: creds.totp,
        }),
      });

      this.session = {
        accessToken: payload?.data?.jwtToken,
        refreshToken: payload?.data?.refreshToken,
        feedToken: payload?.data?.feedToken,
      };

      return {
        success: true,
        data: {
          message: "Authenticated successfully",
          hasAccessToken: !!this.session.accessToken,
          hasRefreshToken: !!this.session.refreshToken,
        },
      };
    } catch (error) {
      this.session = undefined;
      return this.toError("AUTH_FAILED", error);
    }
  }

  async logout(): Promise<BrokerToolResult> {
    if (!this.session?.accessToken) {
      return { success: true, data: { message: "No active session" } };
    }

    try {
      await this.request(ROUTES.logout, {
        method: "POST",
        headers: this.buildHeaders(true),
        body: JSON.stringify({ clientcode: this.credentials.clientCode }),
      });
    } catch {
      // Intentionally ignore broker logout errors and clear local session.
    }

    this.session = undefined;
    return { success: true, data: { message: "Session cleared" } };
  }

  async checkConnection(): Promise<BrokerToolResult> {
    try {
      await this.ensureSession();
      const payload = await this.request(
        `${ROUTES.profile}?refreshToken=${encodeURIComponent(this.session?.refreshToken || "")}`,
        {
          method: "GET",
          headers: this.buildHeaders(true),
        }
      );

      return { success: true, data: payload?.data ?? payload };
    } catch (error) {
      return this.toError("CONNECTION_CHECK_FAILED", error);
    }
  }

  async placeOrder(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.placeOrder, params, "PLACE_ORDER_FAILED");
  }

  async modifyOrder(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.modifyOrder, params, "MODIFY_ORDER_FAILED");
  }

  async cancelOrder(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.cancelOrder, params, "CANCEL_ORDER_FAILED");
  }

  async getOrders(): Promise<BrokerToolResult> {
    return this.secureGet(ROUTES.orderBook, "GET_ORDERS_FAILED");
  }

  async getPositions(): Promise<BrokerToolResult> {
    return this.secureGet(ROUTES.positions, "GET_POSITIONS_FAILED");
  }

  async getHoldings(): Promise<BrokerToolResult> {
    return this.secureGet(ROUTES.holdings, "GET_HOLDINGS_FAILED");
  }

  async getQuote(params: {
    exchange: string;
    tradingsymbol: string;
    symboltoken: string;
  }): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.ltpData, params, "GET_QUOTE_FAILED");
  }

  async getCandles(params: {
    exchange: string;
    symboltoken: string;
    interval: string;
    fromdate: string;
    todate: string;
  }): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.candleData, params, "GET_CANDLES_FAILED");
  }

  async placeGtt(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.gttCreate, params, "PLACE_GTT_FAILED");
  }

  async cancelGtt(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.gttCancel, params, "CANCEL_GTT_FAILED");
  }

  async getGttOrders(params: Record<string, unknown>): Promise<BrokerToolResult> {
    return this.securePost(ROUTES.gttList, params, "GET_GTT_ORDERS_FAILED");
  }

  private async secureGet(path: string, code: string): Promise<BrokerToolResult> {
    try {
      await this.ensureSession();
      const payload = await this.request(path, {
        method: "GET",
        headers: this.buildHeaders(true),
      });
      return { success: true, data: payload?.data ?? payload };
    } catch (error) {
      return this.toError(code, error);
    }
  }

  private async securePost(
    path: string,
    body: Record<string, unknown>,
    code: string
  ): Promise<BrokerToolResult> {
    try {
      await this.ensureSession();
      const payload = await this.request(path, {
        method: "POST",
        headers: this.buildHeaders(true),
        body: JSON.stringify(body),
      });
      return { success: true, data: payload?.data ?? payload };
    } catch (error) {
      return this.toError(code, error);
    }
  }

  private toError(code: string, error: unknown): BrokerToolResult {
    return {
      success: false,
      error: {
        code,
        message: error instanceof Error ? error.message : "Unknown error",
      },
    };
  }
}
