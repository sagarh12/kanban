"use client";

import { useMemo, useState } from "react";
import {
  DndContext,
  DragOverlay,
  PointerSensor,
  useSensor,
  useSensors,
  closestCorners,
  type DragEndEvent,
  type DragStartEvent,
} from "@dnd-kit/core";
import { KanbanColumn } from "@/components/KanbanColumn";
import { KanbanCardPreview } from "@/components/KanbanCardPreview";
import { moveCard, type BoardData, type Column } from "@/lib/kanban";

type KanbanBoardProps = {
  board: BoardData;
  username: string;
  sidebarOpen: boolean;
  onLogout: () => void;
  onSidebarToggle: () => void;
  onRenameColumn: (columnId: string, title: string) => void;
  onAddCard: (columnId: string, title: string, details: string) => void;
  onDeleteCard: (columnId: string, cardId: string) => void;
  onDragEnd: (columns: Column[], cardId: string, targetColumnId: string, cardOrder: string[]) => void;
};

export const KanbanBoard = ({
  board,
  username,
  sidebarOpen,
  onLogout,
  onSidebarToggle,
  onRenameColumn,
  onAddCard,
  onDeleteCard,
  onDragEnd,
}: KanbanBoardProps) => {
  const [activeCardId, setActiveCardId] = useState<string | null>(null);

  const sensors = useSensors(
    useSensor(PointerSensor, { activationConstraint: { distance: 6 } }),
  );

  const cardsById = useMemo(() => board.cards, [board.cards]);

  const handleDragStart = (event: DragStartEvent) => {
    setActiveCardId(event.active.id as string);
  };

  const handleDragEnd = (event: DragEndEvent) => {
    const { active, over } = event;
    setActiveCardId(null);

    if (!over || active.id === over.id) return;

    const newColumns = moveCard(board.columns, active.id as string, over.id as string);
    const targetCol = newColumns.find((c) => c.cardIds.includes(active.id as string));

    if (targetCol) {
      onDragEnd(newColumns, active.id as string, targetCol.id, targetCol.cardIds);
    }
  };

  const activeCard = activeCardId ? cardsById[activeCardId] : null;

  return (
    <div className="relative overflow-hidden">
      <div className="pointer-events-none absolute left-0 top-0 h-[420px] w-[420px] -translate-x-1/3 -translate-y-1/3 rounded-full bg-[radial-gradient(circle,_rgba(32,157,215,0.25)_0%,_rgba(32,157,215,0.05)_55%,_transparent_70%)]" />
      <div className="pointer-events-none absolute bottom-0 right-0 h-[520px] w-[520px] translate-x-1/4 translate-y-1/4 rounded-full bg-[radial-gradient(circle,_rgba(117,57,145,0.18)_0%,_rgba(117,57,145,0.05)_55%,_transparent_75%)]" />

      <main className="relative mx-auto flex min-h-screen max-w-[1600px] flex-col gap-5 px-6 pb-16 pt-6">
        <header className="flex items-center justify-between rounded-2xl border border-[var(--stroke)] bg-white/80 px-5 py-3 shadow-sm backdrop-blur">
          <div className="flex items-center gap-3">
            <div className="flex h-8 w-8 items-center justify-center rounded-lg bg-[var(--secondary-purple)]">
              <svg width="16" height="16" viewBox="0 0 16 16" fill="none">
                <rect x="1" y="2" width="4" height="12" rx="1.5" fill="white" fillOpacity="0.9" />
                <rect x="6" y="2" width="4" height="8" rx="1.5" fill="white" fillOpacity="0.6" />
                <rect x="11" y="2" width="4" height="10" rx="1.5" fill="white" fillOpacity="0.75" />
              </svg>
            </div>
            <span className="font-display text-base font-semibold text-[var(--navy-dark)]">
              Kanban Studio
            </span>
          </div>
          <div className="flex items-center gap-2">
            <span className="mr-1 text-xs text-[var(--gray-text)]">{username}</span>
            <button
              onClick={onSidebarToggle}
              className={`flex items-center gap-1.5 rounded-full px-3 py-1.5 text-xs font-semibold transition ${
                sidebarOpen
                  ? "bg-[var(--secondary-purple)] text-white"
                  : "border border-[var(--stroke)] bg-white text-[var(--navy-dark)] hover:border-[var(--secondary-purple)] hover:text-[var(--secondary-purple)]"
              }`}
            >
              <svg width="13" height="13" viewBox="0 0 13 13" fill="none" stroke="currentColor" strokeWidth="1.5" strokeLinecap="round" strokeLinejoin="round">
                <circle cx="6.5" cy="6.5" r="5.5" />
                <path d="M4.5 8.5c0-1 .5-1.5 2-2s2-1 2-2M6.5 10v.5" />
              </svg>
              AI Chat
            </button>
            <button
              onClick={onLogout}
              className="rounded-full border border-[var(--stroke)] px-3 py-1.5 text-xs font-semibold text-[var(--gray-text)] transition hover:border-[var(--navy-dark)] hover:text-[var(--navy-dark)]"
            >
              Sign out
            </button>
          </div>
        </header>

        <DndContext
          sensors={sensors}
          collisionDetection={closestCorners}
          onDragStart={handleDragStart}
          onDragEnd={handleDragEnd}
        >
          <section className="grid gap-4 lg:grid-cols-5">
            {board.columns.map((column) => (
              <KanbanColumn
                key={column.id}
                column={column}
                cards={column.cardIds.map((id) => board.cards[id]).filter(Boolean)}
                onRename={onRenameColumn}
                onAddCard={onAddCard}
                onDeleteCard={onDeleteCard}
              />
            ))}
          </section>
          <DragOverlay>
            {activeCard ? (
              <div className="w-[260px]">
                <KanbanCardPreview card={activeCard} />
              </div>
            ) : null}
          </DragOverlay>
        </DndContext>
      </main>
    </div>
  );
};
