"use client";

import { useCallback, useEffect, useState } from "react";
import { KanbanBoard } from "@/components/KanbanBoard";
import { LoginPage } from "@/components/LoginPage";
import { ChatSidebar } from "@/components/ChatSidebar";
import { api, type ApiBoardState } from "@/lib/api";
import { type BoardData, type Column } from "@/lib/kanban";

function convertBoard(raw: ApiBoardState): BoardData {
  return {
    columns: raw.columns.map((c) => ({
      id: c.id,
      title: c.title,
      cardIds: c.card_ids,
    })),
    cards: raw.cards,
  };
}

export default function Home() {
  const [token, setToken] = useState<string | null>(null);
  const [username, setUsername] = useState("");
  const [board, setBoard] = useState<BoardData | null>(null);
  const [sidebarOpen, setSidebarOpen] = useState(false);
  const [ready, setReady] = useState(false);

  useEffect(() => {
    const savedToken = localStorage.getItem("token");
    const savedUsername = localStorage.getItem("username");
    if (savedToken) {
      setToken(savedToken);
      setUsername(savedUsername ?? "");
    }
    setReady(true);
  }, []);

  const refreshBoard = useCallback(async (tok: string) => {
    try {
      const raw = await api.getBoard(tok);
      setBoard(convertBoard(raw));
    } catch (err) {
      console.error("Failed to fetch board:", err);
    }
  }, []);

  useEffect(() => {
    if (token) refreshBoard(token);
  }, [token, refreshBoard]);

  const handleLogin = (tok: string, user: string) => {
    localStorage.setItem("token", tok);
    localStorage.setItem("username", user);
    setToken(tok);
    setUsername(user);
  };

  const handleLogout = () => {
    localStorage.removeItem("token");
    localStorage.removeItem("username");
    setToken(null);
    setUsername("");
    setBoard(null);
  };

  const handleRenameColumn = async (columnId: string, title: string) => {
    setBoard((prev) =>
      prev
        ? { ...prev, columns: prev.columns.map((c) => (c.id === columnId ? { ...c, title } : c)) }
        : prev,
    );
    if (token) await api.renameColumn(token, columnId, title);
  };

  const handleAddCard = async (columnId: string, title: string, details: string) => {
    if (!token) return;
    const card = await api.createCard(token, columnId, title, details);
    setBoard((prev) =>
      prev
        ? {
            ...prev,
            cards: { ...prev.cards, [card.id]: card },
            columns: prev.columns.map((c) =>
              c.id === columnId ? { ...c, cardIds: [...c.cardIds, card.id] } : c,
            ),
          }
        : prev,
    );
  };

  const handleDeleteCard = async (columnId: string, cardId: string) => {
    setBoard((prev) =>
      prev
        ? {
            ...prev,
            cards: Object.fromEntries(Object.entries(prev.cards).filter(([id]) => id !== cardId)),
            columns: prev.columns.map((c) =>
              c.id === columnId ? { ...c, cardIds: c.cardIds.filter((id) => id !== cardId) } : c,
            ),
          }
        : prev,
    );
    if (token) await api.deleteCard(token, cardId);
  };

  const handleDragEnd = async (
    columns: Column[],
    cardId: string,
    targetColumnId: string,
    cardOrder: string[],
  ) => {
    setBoard((prev) => (prev ? { ...prev, columns } : prev));
    if (token) await api.moveCard(token, cardId, targetColumnId, cardOrder);
  };

  if (!ready) return null;

  if (!token) return <LoginPage onLogin={handleLogin} />;

  if (!board)
    return (
      <div className="flex min-h-screen items-center justify-center text-sm text-[var(--gray-text)]">
        Loading...
      </div>
    );

  return (
    <div>
      <KanbanBoard
        board={board}
        username={username}
        sidebarOpen={sidebarOpen}
        onLogout={handleLogout}
        onSidebarToggle={() => setSidebarOpen((o) => !o)}
        onRenameColumn={handleRenameColumn}
        onAddCard={handleAddCard}
        onDeleteCard={handleDeleteCard}
        onDragEnd={handleDragEnd}
      />
      {sidebarOpen && (
        <ChatSidebar
          token={token}
          onClose={() => setSidebarOpen(false)}
          onBoardUpdated={() => refreshBoard(token)}
        />
      )}
    </div>
  );
}
