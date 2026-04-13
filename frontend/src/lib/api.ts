export interface ApiCard {
  id: string;
  title: string;
  details: string;
}

export interface ApiColumn {
  id: string;
  title: string;
  card_ids: string[];
}

export interface ApiBoardState {
  columns: ApiColumn[];
  cards: Record<string, ApiCard>;
}

class ApiError extends Error {
  constructor(
    public status: number,
    message: string,
  ) {
    super(message);
  }
}

async function request<T>(
  path: string,
  options: RequestInit = {},
  token?: string,
): Promise<T> {
  const headers: Record<string, string> = {
    "Content-Type": "application/json",
    ...(token ? { Authorization: `Bearer ${token}` } : {}),
    ...((options.headers as Record<string, string>) ?? {}),
  };

  const response = await fetch(path, { ...options, headers });

  if (!response.ok) {
    const data = await response.json().catch(() => ({ detail: "Request failed" }));
    throw new ApiError(response.status, data.detail ?? "Request failed");
  }

  return response.json();
}

export const api = {
  login: (username: string, password: string) =>
    request<{ token: string; user_id: number; username: string }>(
      "/api/auth/login",
      { method: "POST", body: JSON.stringify({ username, password }) },
    ),

  me: (token: string) =>
    request<{ id: number; username: string }>("/api/auth/me", {}, token),

  getBoard: (token: string) =>
    request<ApiBoardState>("/api/board", {}, token),

  renameColumn: (token: string, columnId: string, title: string) =>
    request<{ ok: boolean }>(
      `/api/board/columns/${columnId}/rename`,
      { method: "POST", body: JSON.stringify({ title }) },
      token,
    ),

  createCard: (token: string, columnId: string, title: string, details: string) =>
    request<ApiCard>(
      "/api/cards",
      { method: "POST", body: JSON.stringify({ column_id: columnId, title, details }) },
      token,
    ),

  updateCard: (token: string, cardId: string, title?: string, details?: string) =>
    request<ApiCard>(
      `/api/cards/${cardId}`,
      { method: "PUT", body: JSON.stringify({ title, details }) },
      token,
    ),

  deleteCard: (token: string, cardId: string) =>
    request<{ ok: boolean }>(`/api/cards/${cardId}`, { method: "DELETE" }, token),

  moveCard: (token: string, cardId: string, targetColumnId: string, cardOrder?: string[]) =>
    request<{ ok: boolean }>(
      `/api/cards/${cardId}/move`,
      {
        method: "PUT",
        body: JSON.stringify({ target_column_id: targetColumnId, card_order: cardOrder }),
      },
      token,
    ),

  sendChat: (token: string, message: string) =>
    request<{ response: string; actions_applied: Record<string, unknown>[] }>(
      "/api/chat",
      { method: "POST", body: JSON.stringify({ message }) },
      token,
    ),

  getChatHistory: (token: string) =>
    request<{ role: string; content: string }[]>("/api/chat/history", {}, token),
};
