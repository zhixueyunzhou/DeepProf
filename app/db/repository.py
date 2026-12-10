from __future__ import annotations

from pathlib import Path
from typing import Any

from app.db.connection import connect


class MentorRepository:
    def __init__(self, database_path: Path) -> None:
        self.database_path = database_path

    def list_with_standards(self) -> list[Any]:
        connection = connect(self.database_path)
        try:
            return connection.execute(
                """
                SELECT
                    m.*, s.title AS standard_title,
                    s.class_name AS standard_class_name,
                    s.major_scope AS standard_major_scope,
                    s.source_file AS standard_source_file,
                    s.line_start AS standard_line_start,
                    s.line_end AS standard_line_end,
                    s.content AS standard_content,
                    s.sections_json AS standard_sections_json
                FROM mentors AS m
                JOIN standards AS s ON s.id = m.standard_id
                ORDER BY m.sort_order
                """
            ).fetchall()
        finally:
            connection.close()

    def count_standards(self) -> int:
        connection = connect(self.database_path)
        try:
            row = connection.execute("SELECT COUNT(*) FROM standards").fetchone()
            return int(row[0])
        finally:
            connection.close()
