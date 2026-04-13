"""
SQLite database initialization and utilities
"""

import sqlite3
import os
from pathlib import Path
from typing import Optional

DATABASE_PATH = os.getenv("DATABASE_URL", "sqlite:///./kanban.db").replace("sqlite:///", "")


def get_db_connection():
    """Get a database connection"""
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    """Initialize the database with schema"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    # Create tables
    schema_sql = """
    -- Users table
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        username TEXT UNIQUE NOT NULL,
        password_hash TEXT NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Boards table
    CREATE TABLE IF NOT EXISTS boards (
        id TEXT PRIMARY KEY,
        user_id INTEGER NOT NULL REFERENCES users(id),
        title TEXT DEFAULT 'My Board',
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Columns table
    CREATE TABLE IF NOT EXISTS columns (
        id TEXT PRIMARY KEY,
        board_id TEXT NOT NULL REFERENCES boards(id),
        title TEXT NOT NULL,
        position INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Cards table
    CREATE TABLE IF NOT EXISTS cards (
        id TEXT PRIMARY KEY,
        column_id TEXT NOT NULL REFERENCES columns(id),
        title TEXT NOT NULL,
        details TEXT,
        position INTEGER NOT NULL,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
        updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Chat messages table
    CREATE TABLE IF NOT EXISTS chat_messages (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        board_id TEXT NOT NULL REFERENCES boards(id),
        role TEXT NOT NULL,
        content TEXT NOT NULL,
        metadata TEXT,
        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
    );

    -- Create index for faster queries
    CREATE INDEX IF NOT EXISTS idx_boards_user_id ON boards(user_id);
    CREATE INDEX IF NOT EXISTS idx_columns_board_id ON columns(board_id);
    CREATE INDEX IF NOT EXISTS idx_cards_column_id ON cards(column_id);
    CREATE INDEX IF NOT EXISTS idx_chat_messages_board_id ON chat_messages(board_id);
    """
    
    # Execute each statement separately to avoid issues with multiple statements
    for statement in schema_sql.split(';'):
        statement = statement.strip()
        if statement:
            cursor.execute(statement)
    
    conn.commit()
    conn.close()
    
    print(f"✓ Database initialized at {DATABASE_PATH}")


def seed_test_data():
    """Seed test data for development"""
    conn = get_db_connection()
    cursor = conn.cursor()
    
    try:
        # Check if test data already exists
        cursor.execute("SELECT COUNT(*) FROM users WHERE username = ?", ("user",))
        if cursor.fetchone()[0] > 0:
            print("Test data already exists, skipping seed")
            return
        
        # Create test user (MVP uses hardcoded credentials)
        cursor.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            ("user", "hashed_password_placeholder")
        )
        
        # Create test board
        cursor.execute(
            "INSERT INTO boards (id, user_id, title) VALUES (?, ?, ?)",
            ("board-user-1", 1, "Default Board")
        )
        
        # Create columns with fixed positions
        columns = [
            ("col-backlog", "board-user-1", "Backlog", 0),
            ("col-discovery", "board-user-1", "Discovery", 1),
            ("col-progress", "board-user-1", "In Progress", 2),
            ("col-review", "board-user-1", "Review", 3),
            ("col-done", "board-user-1", "Done", 4),
        ]
        
        for col_id, board_id, title, pos in columns:
            cursor.execute(
                "INSERT INTO columns (id, board_id, title, position) VALUES (?, ?, ?, ?)",
                (col_id, board_id, title, pos)
            )
        
        # Create test cards
        cards = [
            ("card-1", "col-backlog", "Align roadmap themes", "Draft quarterly themes with impact statements and metrics.", 0),
            ("card-2", "col-backlog", "Gather customer signals", "Review support tags, sales notes, and churn feedback.", 1),
            ("card-3", "col-discovery", "Prototype analytics view", "Sketch initial dashboard layout and key drill-downs.", 0),
            ("card-4", "col-progress", "Refine status language", "Standardize column labels and tone across the board.", 0),
            ("card-5", "col-progress", "Design card layout", "Add hierarchy and spacing for scanning dense lists.", 1),
            ("card-6", "col-review", "QA micro-interactions", "Verify hover, focus, and loading states.", 0),
            ("card-7", "col-done", "Ship marketing page", "Final copy approved and asset pack delivered.", 0),
            ("card-8", "col-done", "Close onboarding sprint", "Document release notes and share internally.", 1),
        ]
        
        for card_id, col_id, title, details, pos in cards:
            cursor.execute(
                "INSERT INTO cards (id, column_id, title, details, position) VALUES (?, ?, ?, ?, ?)",
                (card_id, col_id, title, details, pos)
            )
        
        conn.commit()
        print("✓ Test data seeded successfully")
        
    except Exception as e:
        print(f"Error seeding test data: {e}")
        conn.rollback()
    finally:
        conn.close()


if __name__ == "__main__":
    init_db()
    seed_test_data()
