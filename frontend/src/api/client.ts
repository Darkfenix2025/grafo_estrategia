const API_BASE = "http://localhost:8003/api";

async function request<T>(path: string, options?: RequestInit): Promise<T> {
  const res = await fetch(`${API_BASE}${path}`, {
    headers: { "Content-Type": "application/json", ...options?.headers },
    ...options,
  });
  if (!res.ok) {
    const err = await res.json().catch(() => ({ detail: res.statusText }));
    throw new Error(err.detail || "Error de API");
  }
  return res.json();
}

// --- Clients ---
export const getClients = () => request<Client[]>("/clients/");
export const getClient = (id: number) => request<Client>(`/clients/${id}`);
export const createClient = (data: { name: string; dni?: string }) =>
  request<Client>("/clients/", { method: "POST", body: JSON.stringify(data) });

// --- Cases ---
export const getCases = (params?: { client_id?: number; case_type?: string }) => {
  const q = new URLSearchParams();
  if (params?.client_id) q.set("client_id", String(params.client_id));
  if (params?.case_type) q.set("case_type", params.case_type);
  const qs = q.toString();
  return request<Case[]>(`/cases/${qs ? `?${qs}` : ""}`);
};
export const getCase = (id: number) => request<Case>(`/cases/${id}`);
export const ingestCase = (formData: FormData) =>
  request<IngestResult>("/cases/ingest", { method: "POST", body: formData });
export const getSuggestedHallazgos = (caseId: number) =>
  request<Hallazgo[]>(`/cases/${caseId}/suggested-hallazgos`);

// --- Analysis ---
export const runAnalysis = (clientId: number) =>
  request<{ patterns: Pattern[]; count: number }>(`/analysis/${clientId}`);
export const searchSemantic = (query: string, caseIds?: number[]) =>
  request<{ results: any[]; analysis: string }>("/analysis/search", {
    method: "POST",
    body: JSON.stringify({ query, case_ids: caseIds, n_results: 10 }),
  });

// --- Patterns ---
export const getPatterns = (clientId: number) =>
  request<Pattern[]>(`/patterns/${clientId}`);

// --- Hallazgos ---
export const getHallazgos = (params?: { hallazgo_type?: string; area_legal?: string }) => {
  const q = new URLSearchParams();
  if (params?.hallazgo_type) q.set("hallazgo_type", params.hallazgo_type);
  if (params?.area_legal) q.set("area_legal", params.area_legal);
  const qs = q.toString();
  return request<Hallazgo[]>(`/hallazgos/${qs ? `?${qs}` : ""}`);
};
export const getHallazgo = (id: number) => request<Hallazgo>(`/hallazgos/${id}`);
export const createHallazgo = (data: Partial<Hallazgo>) =>
  request<Hallazgo>("/hallazgos/", { method: "POST", body: JSON.stringify(data) });
export const updateHallazgo = (id: number, data: Partial<Hallazgo>) =>
  request<Hallazgo>(`/hallazgos/${id}`, { method: "PUT", body: JSON.stringify(data) });
export const deleteHallazgo = (id: number) =>
  request<{ ok: boolean }>(`/hallazgos/${id}`, { method: "DELETE" });
export const searchHallazgos = (query: string) =>
  request<any>("/hallazgos/search", { method: "POST", body: JSON.stringify({ query }) });
export const linkHallazgoToCase = (hallazgoId: number, caseId: number) =>
  request<any>(`/hallazgos/${hallazgoId}/link-case/${caseId}`, { method: "POST" });

// --- Presentaciones ---
export const getPresentaciones = (params?: { case_id?: number }) => {
  const q = new URLSearchParams();
  if (params?.case_id) q.set("case_id", String(params.case_id));
  const qs = q.toString();
  return request<Presentacion[]>(`/presentaciones/${qs ? `?${qs}` : ""}`);
};
export const getPresentacion = (id: number) => request<Presentacion>(`/presentaciones/${id}`);
export const getPresentacionDetails = (id: number) =>
  request<{ presentacion: Presentacion; hallazgos: Hallazgo[] }>(`/presentaciones/${id}/details`);
export const createPresentacion = (data: Partial<Presentacion>) =>
  request<Presentacion>("/presentaciones/", { method: "POST", body: JSON.stringify(data) });
export const updatePresentacion = (id: number, data: Partial<Presentacion>) =>
  request<Presentacion>(`/presentaciones/${id}`, { method: "PUT", body: JSON.stringify(data) });
export const deletePresentacion = (id: number) =>
  request<{ ok: boolean }>(`/presentaciones/${id}`, { method: "DELETE" });
export const linkHallazgoToPres = (presId: number, hallazgoId: number) =>
  request<any>(`/presentaciones/${presId}/link-hallazgo/${hallazgoId}`, { method: "POST" });

// --- Graph ---
export const getClientGraph = (clientId: number) =>
  request<GraphData>(`/clients/${clientId}/graph`);
export const getFullGraph = () => request<GraphData>("/graph/relations");

// --- Chat ---
export const createChatSession = (caseId: number) =>
  request<ChatSession>("/chat/sessions", { method: "POST", body: JSON.stringify({ case_id: caseId }) });
export const getChatMessages = (sessionId: number) =>
  request<ChatMessage[]>(`/chat/sessions/${sessionId}/messages`);
export const sendChatMessage = async (sessionId: number, content: string, onToken: (t: string) => void) => {
  const res = await fetch(`${API_BASE}/chat/sessions/${sessionId}/messages`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ content }),
  });
  const reader = res.body?.getReader();
  const decoder = new TextDecoder();
  if (!reader) return;
  while (true) {
    const { done, value } = await reader.read();
    if (done) break;
    const text = decoder.decode(value);
    for (const line of text.split("\n")) {
      if (line.startsWith("data: ")) {
        const data = JSON.parse(line.slice(6));
        if (data.token) onToken(data.token);
        if (data.done || data.error) return;
      }
    }
  }
};
export const saveChatAsPresentacion = (sessionId: number) =>
  request<{ presentacion_id: number; title: string }>(`/chat/sessions/${sessionId}/save`, { method: "POST" });

// --- Types ---
export interface Client {
  id: number;
  name: string;
  dni?: string;
  folder_path?: string;
  created_at: string;
}

export interface Case {
  id: number;
  client_id: number;
  case_number?: string;
  case_type?: string;
  source?: string;
  status?: string;
  last_date?: string;
  file_path?: string;
  summary?: string;
  created_at: string;
}

export interface IngestResult {
  case_id: number;
  client_id: number;
  sections_count: number;
  summary: string;
}

export interface Pattern {
  id: number;
  client_id: number;
  pattern_type: string;
  title: string;
  description: string;
  related_cases?: string;
  priority?: string;
  created_at: string;
}

export interface Hallazgo {
  id: number;
  title: string;
  description: string;
  hallazgo_type: string;
  area_legal?: string;
  jurisdiccion?: string;
  tags?: string;
  source_case_id?: number;
  is_reusable?: boolean;
  created_at: string;
  updated_at: string;
}

export interface Presentacion {
  id: number;
  title: string;
  presentacion_type: string;
  case_id?: number;
  content?: string;
  file_path?: string;
  estado?: string;
  resultado?: string;
  created_at: string;
  updated_at: string;
}

export interface GraphNode {
  id: string;
  label: string;
  type: string;
  data: Record<string, any>;
}

export interface GraphEdge {
  id: string;
  source: string;
  target: string;
  label: string;
}

export interface GraphData {
  nodes: GraphNode[];
  edges: GraphEdge[];
}

export interface ChatSession {
  id: number;
  case_id: number;
  created_at: string;
}

export interface ChatMessage {
  id: number;
  session_id: number;
  role: string;
  content: string;
  created_at: string;
}
