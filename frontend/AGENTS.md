# Frontend Codebase Overview

## Technology Stack

- **Framework**: Next.js 16.1.6 with React 19.2.3
- **Language**: TypeScript 5
- **Styling**: Tailwind CSS 4
- **Drag & Drop**: @dnd-kit (version 6.3.1 core, 10.0.0 sortable)
- **Testing**: Vitest 3.2.4 (unit), Playwright 1.58 (e2e)
- **Build Tools**: PostCSS 4, ESLint 9

## Project Structure

```
frontend/
├── src/
│   ├── app/
│   │   ├── globals.css       # Global styles with CSS variables
│   │   ├── layout.tsx        # Root layout component
│   │   └── page.tsx          # Home page (renders KanbanBoard)
│   ├── components/
│   │   ├── KanbanBoard.tsx   # Main board orchestrator (client component)
│   │   ├── KanbanColumn.tsx  # Column component with drop zone
│   │   ├── KanbanCard.tsx    # Individual card component
│   │   ├── KanbanCardPreview.tsx # Drag preview overlay
│   │   ├── NewCardForm.tsx   # Add new card form
│   │   ├── KanbanBoard.test.tsx # Board component tests
│   │   └── KanbanCard.test.tsx
│   └── lib/
│       ├── kanban.ts        # Core board logic (move card, create id, initial data)
│       └── kanban.test.ts   # Kanban utilities tests
├── public/                   # Static assets
├── tests/
│   ├── kanban.spec.ts       # Playwright e2e tests
│   ├── setup.ts             # Vitest setup
│   └── vitest.d.ts          # Vitest type definitions
└── package.json             # Dependencies & scripts
```

## Color Scheme Implementation

CSS variables defined in `globals.css`:
- `--accent-yellow`: `#ecad0a`
- `--blue-primary`: `#209dd7`
- `--purple-secondary`: `#753991`
- `--navy-dark`: `#032147`
- `--gray-text`: `#888888`

## Core Components

### KanbanBoard
- Manages overall board state (columns + cards)
- Handles drag-and-drop orchestration via @dnd-kit
- Implements card operations: create, rename, delete, move
- Column rename logic
- Currently uses local React state (will connect to backend API in Part 7)

### KanbanColumn
- Represents a single column on the board
- Editable column title
- Drop zone for card drag-and-drop
- Displays card count
- Add new card form at bottom

### KanbanCard
- Displays card title and details
- Deletable
- Sortable within/across columns

### NewCardForm
- Modal form to add cards to a column
- Title and details input
- Submit/cancel actions

## Data Model

```typescript
type Card = {
  id: string;
  title: string;
  details: string;
};

type Column = {
  id: string;
  title: string;
  cardIds: string[];
};

type BoardData = {
  columns: Column[];
  cards: Record<string, Card>;
};
```

## Current State Management

- All state lives in `KanbanBoard` component using `useState`
- Props passed down to child components
- Initial data provided by `initialData` from kanban.ts
- No backend integration yet

## Testing

### Unit Tests (Vitest)
- Test utilities in `lib/kanban.ts` (moveCard, createId, etc.)
- Component rendering and interactions
- Commands: `npm run test:unit`, `npm run test:unit:watch`

### E2E Tests (Playwright)
- Full user flows: drag, drop, rename, create, delete
- Commands: `npm run test:e2e`

### Coverage
- Currently covers core component behavior
- Will need expansion for backend integration (Part 7)

## Running Locally

```bash
npm install
npm run dev     # Dev server at http://localhost:3000
npm run build   # Build static site
npm run test:unit
npm run test:e2e
npm run lint
```

## Future Integration Points

- **Part 3**: Build frontend and serve as static site from backend
- **Part 4**: Add login screen before KanbanBoard
- **Part 7**: Replace local state with backend API calls
- **Part 10**: Add AI chat sidebar with Kanban mutations

## Notes for Backend Integration

- KanbanBoard would benefit from custom hook `useBoard()` to manage API calls
- Consider Context API or state management library if complexity grows
- All board mutations should be abstracted into service functions for easy API integration
