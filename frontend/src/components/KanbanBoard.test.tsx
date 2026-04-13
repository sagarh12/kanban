import { render, screen, within } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { useState } from "react";
import { KanbanBoard } from "@/components/KanbanBoard";
import { initialData, type BoardData, type Column } from "@/lib/kanban";

const getFirstColumn = () => screen.getAllByTestId(/column-/i)[0];

// Stateful wrapper so controlled inputs work correctly in tests
function BoardWrapper({ initialBoard = initialData }: { initialBoard?: BoardData }) {
  const [board, setBoard] = useState(initialBoard);

  const handleRenameColumn = (columnId: string, title: string) => {
    setBoard((prev) => ({
      ...prev,
      columns: prev.columns.map((c) => (c.id === columnId ? { ...c, title } : c)),
    }));
  };

  const handleAddCard = async (columnId: string, title: string, details: string) => {
    const cardId = `card-${Date.now()}`;
    setBoard((prev) => ({
      ...prev,
      cards: { ...prev.cards, [cardId]: { id: cardId, title, details } },
      columns: prev.columns.map((c) =>
        c.id === columnId ? { ...c, cardIds: [...c.cardIds, cardId] } : c
      ),
    }));
  };

  const handleDeleteCard = (columnId: string, cardId: string) => {
    setBoard((prev) => ({
      ...prev,
      cards: Object.fromEntries(Object.entries(prev.cards).filter(([id]) => id !== cardId)),
      columns: prev.columns.map((c) =>
        c.id === columnId ? { ...c, cardIds: c.cardIds.filter((id) => id !== cardId) } : c
      ),
    }));
  };

  const handleDragEnd = async (_cols: Column[], _cardId: string, _targetColId: string, _cardOrder: string[]) => {};

  return (
    <KanbanBoard
      board={board}
      username="testuser"
      sidebarOpen={false}
      onLogout={() => {}}
      onSidebarToggle={() => {}}
      onRenameColumn={handleRenameColumn}
      onAddCard={handleAddCard}
      onDeleteCard={handleDeleteCard}
      onDragEnd={handleDragEnd}
    />
  );
}

describe("KanbanBoard", () => {
  it("renders five columns", () => {
    render(<BoardWrapper />);
    expect(screen.getAllByTestId(/column-/i)).toHaveLength(5);
  });

  it("renames a column", async () => {
    render(<BoardWrapper />);
    const column = getFirstColumn();
    const input = within(column).getByLabelText("Column title");
    await userEvent.clear(input);
    await userEvent.type(input, "New Name");
    expect(input).toHaveValue("New Name");
  });

  it("adds and removes a card", async () => {
    const emptyBoard: BoardData = {
      columns: [
        { id: "col-1", title: "To Do", cardIds: [] },
        { id: "col-2", title: "Done", cardIds: [] },
        { id: "col-3", title: "Review", cardIds: [] },
        { id: "col-4", title: "In Progress", cardIds: [] },
        { id: "col-5", title: "Backlog", cardIds: [] },
      ],
      cards: {},
    };

    render(<BoardWrapper initialBoard={emptyBoard} />);

    const column = getFirstColumn();
    const addButton = within(column).getByRole("button", {
      name: /add a card/i,
    });
    await userEvent.click(addButton);

    const titleInput = within(column).getByPlaceholderText(/card title/i);
    await userEvent.type(titleInput, "New card");
    const detailsInput = within(column).getByPlaceholderText(/details/i);
    await userEvent.type(detailsInput, "Notes");

    await userEvent.click(within(column).getByRole("button", { name: /add card/i }));

    expect(within(column).getByText("New card")).toBeInTheDocument();

    const deleteButton = within(column).getByRole("button", {
      name: /delete new card/i,
    });
    await userEvent.click(deleteButton);

    expect(within(column).queryByText("New card")).not.toBeInTheDocument();
  });
});
