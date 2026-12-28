import { HealthStatus, HistoryItem, StartupInput, ValidationResult } from "../types/startup";

const API_BASE = (import.meta.env.VITE_API_BASE_URL as string | undefined) || "/api";

async function handleResponse<T>(resp: Response): Promise<T> {
  if (!resp.ok) {
    let detail = `HTTP ${resp.status}`;
    try {
      const data = await resp.json();
      if (data?.detail) {
        detail = typeof data.detail === "string" ? data.detail : JSON.stringify(data.detail);
      }
    } catch {
      // keep HTTP status fallback
    }
    throw new Error(detail);
  }
  return (await resp.json()) as T;
}

export async function fetchHealth(): Promise<HealthStatus> {
  const resp = await fetch(`${API_BASE}/health`);
  return handleResponse<HealthStatus>(resp);
}

export async function fetchMlEvaluation(): Promise<any> {
  const resp = await fetch(`${API_BASE}/ml/evaluation`);
  return handleResponse<any>(resp);
}

export async function analyzeStartup(payload: StartupInput): Promise<ValidationResult> {
  const resp = await fetch(`${API_BASE}/analyze-startup`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify(payload),
  });
  return handleResponse<ValidationResult>(resp);
}

export async function fetchHistory(limit = 100): Promise<HistoryItem[]> {
  const resp = await fetch(`${API_BASE}/analysis-history?limit=${limit}`);
  return handleResponse<HistoryItem[]>(resp);
}

export async function fetchAnalysisDetail(analysisId: number): Promise<ValidationResult> {
  const resp = await fetch(`${API_BASE}/analysis/${analysisId}`);
  return handleResponse<ValidationResult>(resp);
}

export async function deleteAnalysis(analysisId: number): Promise<void> {
  const resp = await fetch(`${API_BASE}/analysis/${analysisId}`, { method: "DELETE" });
  await handleResponse(resp);
}

export function getPdfDownloadUrl(analysisId: number): string {
  return `${API_BASE}/analysis/${analysisId}/pdf`;
}
