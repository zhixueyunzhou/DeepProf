from __future__ import annotations

from datetime import datetime, timezone
import json
from pathlib import Path
import sqlite3

from app.db.connection import connect
from app.schemas.conversation import (
    ConversationDetail,
    ConversationMessage,
    ConversationMetrics,
    ConversationSummary,
)


_SCHEMA = """
CREATE TABLE IF NOT EXISTS conversations (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    mentor_id TEXT NOT NULL,
    mentor_name TEXT NOT NULL,
    category TEXT NOT NULL,
    major TEXT NOT NULL,
    title TEXT NOT NULL,
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL,
    pinned INTEGER NOT NULL DEFAULT 0
);

CREATE TABLE IF NOT EXISTS conversation_messages (
    conversation_id INTEGER NOT NULL
        REFERENCES conversations(id) ON DELETE CASCADE,
    position INTEGER NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('user', 'assistant')),
    content TEXT NOT NULL,
    metrics_json TEXT,
    PRIMARY KEY (conversation_id, position)
);

"""


class ConversationRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path.resolve()

    @staticmethod
    def _ensure_schema(connection: sqlite3.Connection) -> None:
        connection.executescript(_SCHEMA)
        columns = {
            str(row["name"])
            for row in connection.execute(
                "PRAGMA table_info(conversations)"
            ).fetchall()
        }
        if "pinned" not in columns:
            connection.execute(
                "ALTER TABLE conversations "
                "ADD COLUMN pinned INTEGER NOT NULL DEFAULT 0"
            )
        connection.execute(
            """
            CREATE INDEX IF NOT EXISTS idx_conversations_pinned_updated
            ON conversations(pinned DESC, updated_at DESC)
            """
        )

    def _summary(self, row: sqlite3.Row) -> ConversationSummary:
        return ConversationSummary(
            id=int(row["id"]),
            title=str(row["title"]),
            mentor_id=str(row["mentor_id"]),
            mentor_name=str(row["mentor_name"]),
            category=str(row["category"]),
            major=str(row["major"]),
            created_at=datetime.fromisoformat(str(row["created_at"])),
            updated_at=datetime.fromisoformat(str(row["updated_at"])),
            message_count=int(row["message_count"]),
            pinned=bool(row["pinned"]),
        )

    def list(self, *, limit: int = 100, offset: int = 0) -> list[ConversationSummary]:
        connection = connect(self.database_path)
        try:
            self._ensure_schema(connection)
            rows = connection.execute(
                """
                SELECT
                    c.*,
                    (
                        SELECT COUNT(*)
                        FROM conversation_messages AS m
                        WHERE m.conversation_id = c.id
                    ) AS message_count
                FROM conversations AS c
                ORDER BY c.pinned DESC, c.updated_at DESC, c.id DESC
                LIMIT ? OFFSET ?
                """,
                (limit, offset),
            ).fetchall()
            return [self._summary(row) for row in rows]
        finally:
            connection.close()

    def get(self, conversation_id: int) -> ConversationDetail | None:
        connection = connect(self.database_path)
        try:
            self._ensure_schema(connection)
            row = connection.execute(
                """
                SELECT
                    c.*,
                    (
                        SELECT COUNT(*)
                        FROM conversation_messages AS m
                        WHERE m.conversation_id = c.id
                    ) AS message_count
                FROM conversations AS c
                WHERE c.id = ?
                """,
                (conversation_id,),
            ).fetchone()
            if not row:
                return None

            message_rows = connection.execute(
                """
                SELECT role, content, metrics_json
                FROM conversation_messages
                WHERE conversation_id = ?
                ORDER BY position
                """,
                (conversation_id,),
            ).fetchall()
            summary = self._summary(row)
            messages = [
                ConversationMessage(
                    role=message["role"],
                    content=message["content"],
                    metrics=(
                        ConversationMetrics.model_validate_json(
                            message["metrics_json"]
                        )
                        if message["metrics_json"]
                        else None
                    ),
                )
                for message in message_rows
            ]
            return ConversationDetail(
                **summary.model_dump(),
                messages=messages,
            )
        finally:
            connection.close()

    def save(
        self,
        *,
        conversation_id: int | None,
        mentor_id: str,
        mentor_name: str,
        category: str,
        major: str,
        title: str,
        messages: list[ConversationMessage],
    ) -> ConversationDetail:
        connection = connect(self.database_path)
        now = datetime.now(timezone.utc).isoformat(timespec="microseconds")
        try:
            self._ensure_schema(connection)
            with connection:
                if conversation_id is None:
                    cursor = connection.execute(
                        """
                        INSERT INTO conversations (
                            mentor_id, mentor_name, category, major,
                            title, created_at, updated_at, pinned
                        )
                        VALUES (?, ?, ?, ?, ?, ?, ?, 0)
                        """,
                        (
                            mentor_id,
                            mentor_name,
                            category,
                            major,
                            title,
                            now,
                            now,
                        ),
                    )
                    saved_id = int(cursor.lastrowid)
                else:
                    existing = connection.execute(
                        "SELECT id FROM conversations WHERE id = ?",
                        (conversation_id,),
                    ).fetchone()
                    if not existing:
                        raise LookupError("对话不存在")
                    saved_id = conversation_id
                    connection.execute(
                        """
                        UPDATE conversations
                        SET mentor_id = ?,
                            mentor_name = ?,
                            category = ?,
                            major = ?,
                            updated_at = ?
                        WHERE id = ?
                        """,
                        (
                            mentor_id,
                            mentor_name,
                            category,
                            major,
                            now,
                            saved_id,
                        ),
                    )
                    connection.execute(
                        "DELETE FROM conversation_messages WHERE conversation_id = ?",
                        (saved_id,),
                    )

                connection.executemany(
                    """
                    INSERT INTO conversation_messages (
                        conversation_id, position, role, content, metrics_json
                    )
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    [
                        (
                            saved_id,
                            position,
                            message.role,
                            message.content,
                            (
                                json.dumps(
                                    message.metrics.model_dump(
                                        mode="json",
                                        by_alias=True,
                                        exclude_none=True,
                                    ),
                                    ensure_ascii=False,
                                    separators=(",", ":"),
                                )
                                if message.metrics
                                else None
                            ),
                        )
                        for position, message in enumerate(messages)
                    ],
                )
        finally:
            connection.close()

        saved = self.get(saved_id)
        if not saved:
            raise LookupError("对话保存失败")
        return saved

    def update(
        self,
        conversation_id: int,
        *,
        title: str | None,
        pinned: bool | None,
    ) -> ConversationDetail | None:
        assignments: list[str] = []
        values: list[object] = []
        if title is not None:
            assignments.append("title = ?")
            values.append(title)
        if pinned is not None:
            assignments.append("pinned = ?")
            values.append(int(pinned))
        if not assignments:
            return self.get(conversation_id)

        connection = connect(self.database_path)
        try:
            self._ensure_schema(connection)
            with connection:
                cursor = connection.execute(
                    f"""
                    UPDATE conversations
                    SET {", ".join(assignments)}
                    WHERE id = ?
                    """,
                    (*values, conversation_id),
                )
                if cursor.rowcount == 0:
                    return None
        finally:
            connection.close()
        return self.get(conversation_id)

    def delete(self, conversation_id: int) -> bool:
        connection = connect(self.database_path)
        try:
            self._ensure_schema(connection)
            with connection:
                cursor = connection.execute(
                    "DELETE FROM conversations WHERE id = ?",
                    (conversation_id,),
                )
                return cursor.rowcount > 0
        finally:
            connection.close()

    def delete_all(self) -> int:
        connection = connect(self.database_path)
        try:
            self._ensure_schema(connection)
            with connection:
                row = connection.execute(
                    "SELECT COUNT(*) FROM conversations"
                ).fetchone()
                connection.execute("DELETE FROM conversations")
            return int(row[0]) if row else 0
        finally:
            connection.close()
