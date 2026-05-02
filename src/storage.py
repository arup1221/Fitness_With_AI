from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any

from .models import UserProfile


class Repository:
    def __init__(self, db_path: Path):
        self.db_path = db_path
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self._init_db()

    def _connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS user_profile (
                    id INTEGER PRIMARY KEY CHECK (id = 1),
                    payload TEXT NOT NULL,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS food_analysis (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    food_name TEXT NOT NULL,
                    food_input TEXT NOT NULL,
                    analysis TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )
            conn.execute(
                """
                CREATE TABLE IF NOT EXISTS meal_feedback (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    food_name TEXT NOT NULL,
                    feedback TEXT NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                )
                """
            )

    def save_profile(self, profile: UserProfile) -> None:
        payload = profile.model_dump_json()
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO user_profile (id, payload, updated_at)
                VALUES (1, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(id) DO UPDATE SET payload = excluded.payload, updated_at = CURRENT_TIMESTAMP
                """,
                (payload,),
            )

    def load_profile(self) -> UserProfile | None:
        with self._connect() as conn:
            row = conn.execute("SELECT payload FROM user_profile WHERE id = 1").fetchone()
        return UserProfile.model_validate_json(row["payload"]) if row else None

    def save_analysis(self, food_name: str, food_input: dict[str, Any], analysis: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO food_analysis (food_name, food_input, analysis) VALUES (?, ?, ?)",
                (food_name, json.dumps(food_input), json.dumps(analysis)),
            )

    def list_analyses(self, limit: int = 10) -> list[dict[str, Any]]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT food_name, food_input, analysis, created_at FROM food_analysis ORDER BY id DESC LIMIT ?",
                (limit,),
            ).fetchall()
        return [
            {
                "food_name": row["food_name"],
                "food_input": json.loads(row["food_input"]),
                "analysis": json.loads(row["analysis"]),
                "created_at": row["created_at"],
            }
            for row in rows
        ]

    def save_feedback(self, food_name: str, feedback: dict[str, Any]) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO meal_feedback (food_name, feedback) VALUES (?, ?)",
                (food_name, json.dumps(feedback)),
            )

    def reset_user(self) -> dict[str, Any]:
        with self._connect() as conn:
            conn.execute("DELETE FROM user_profile")
            conn.execute("DELETE FROM food_analysis")
            conn.execute("DELETE FROM meal_feedback")
        return {
            "reset_complete": True,
            "cleared_items": ["user_profile", "food_analysis", "meal_feedback"],
            "retained_items": ["global_food_knowledge", "global_prompt_templates"],
            "next_step": "start_onboarding",
        }
