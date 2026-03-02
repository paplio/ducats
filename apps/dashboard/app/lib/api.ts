import type {
  LabItem,
  OrderItem,
  Overview,
  PromotionProposalItem,
  SettingsResponse,
  StrategyCard,
  TradeItem
} from "./types";

const apiBase = process.env.NEXT_PUBLIC_API_BASE_URL || "http://localhost:8000";

async function fetchJSON<T>(path: string): Promise<T> {
  const response = await fetch(`${apiBase}${path}`, { cache: "no-store" });
  if (!response.ok) {
    throw new Error(`Failed to fetch ${path}`);
  }
  return response.json() as Promise<T>;
}

export async function getOverview(): Promise<Overview> {
  return fetchJSON<Overview>("/api/overview");
}

export async function getStrategies(): Promise<StrategyCard[]> {
  return fetchJSON<StrategyCard[]>("/api/strategies");
}

export async function getTrades(): Promise<TradeItem[]> {
  return fetchJSON<TradeItem[]>("/api/trades");
}

export async function getOrders(): Promise<OrderItem[]> {
  return fetchJSON<OrderItem[]>("/api/orders");
}

export async function getLabRuns(): Promise<LabItem[]> {
  return fetchJSON<LabItem[]>("/api/lab");
}

export async function getLabProposals(): Promise<PromotionProposalItem[]> {
  return fetchJSON<PromotionProposalItem[]>("/api/lab/proposals");
}

export async function getSettings(): Promise<SettingsResponse> {
  return fetchJSON<SettingsResponse>("/api/settings");
}
