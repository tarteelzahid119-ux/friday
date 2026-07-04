"""Database management for F.R.I.D.A.Y.

This handles:
- Reminders (store and check if they're due)
- Action log (every tool call gets recorded)

Think of it as the "memory" where we write everything down.
"""

import sqlite3
from datetime import datetime
from pathlib import Path
from typing import Optional
import json
from config import Config


class Database:
    """Manages SQLite database for reminders and logs."""
    
    def __init__(self, db_path: str = None):
        self.db_path = Path(db_path or Config.DB_PATH)
        self._init_db()
    
    def _init_db(self) -> None:
        """Create tables if they don't exist."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            
            # Reminders table
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS reminders (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    text TEXT NOT NULL,
                    due_at TIMESTAMP NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    completed BOOLEAN DEFAULT 0
                )
            """)
            
            # Action log table (every tool call)
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS action_log (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    timestamp TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    tool_name TEXT NOT NULL,
                    arguments TEXT NOT NULL,
                    result TEXT NOT NULL,
                    error TEXT
                )
            """)
            
            conn.commit()
    
    def add_reminder(self, text: str, due_at: datetime) -> int:
        """Add a reminder. Returns the reminder ID."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO reminders (text, due_at)
                VALUES (?, ?)
                """,
                (text, due_at.isoformat())
            )
            conn.commit()
            return cursor.lastrowid
    
    def get_due_reminders(self) -> list[dict]:
        """Get all reminders that are due now or in the past and not completed."""
        with sqlite3.connect(self.db_path) as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute("""
                SELECT id, text, due_at
                FROM reminders
                WHERE completed = 0 AND due_at <= datetime('now')
                ORDER BY due_at ASC
            """)
            return [dict(row) for row in cursor.fetchall()]
    
    def mark_reminder_done(self, reminder_id: int) -> None:
        """Mark a reminder as completed."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                "UPDATE reminders SET completed = 1 WHERE id = ?",
                (reminder_id,)
            )
            conn.commit()
    
    def log_tool_call(
        self,
        tool_name: str,
        arguments: dict,
        result: str,
        error: Optional[str] = None
    ) -> None:
        """Log a tool call to the action log."""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO action_log (tool_name, arguments, result, error)
                VALUES (?, ?, ?, ?)
                """,
                (
                    tool_name,
                    json.dumps(arguments),
                    result,
                    error
                )
            )
            conn.commit()


# Create a global database instance
db = Database()
