from __future__ import annotations

import json
import os
from pathlib import Path
import shutil
import sqlite3
import tempfile
from types import SimpleNamespace
from unittest import IsolatedAsyncioTestCase
from unittest.mock import AsyncMock, patch

from httpx import ASGITransport, AsyncClient

from app.core.config import reset_settings
from app.main import app
from app.services.chat_service import _clean_public_content, build_system_prompt
from app.services.mentor_service import get_mentor_service, reset_mentor_service


class ApiTests(IsolatedAsyncioTestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.temporary_directory = tempfile.TemporaryDirectory()
        cls.database_path = Path(cls.temporary_directory.name) / "test.sqlite3"
        shutil.copy2(
            Path(__file__).resolve().parents[1] / "data" / "deepprof.sqlite3",
            cls.database_path,
        )
        cls.environment = patch.dict(
            os.environ,
            {"DEEPPROF_DB_PATH": str(cls.database_path)},
        )
        cls.environment.start()
        reset_settings()
        reset_mentor_service()

    @classmethod
    def tearDownClass(cls) -> None:
        reset_mentor_service()
        reset_settings()
        cls.environment.stop()
        cls.temporary_directory.cleanup()

    async def asyncSetUp(self) -> None:
        self.client = AsyncClient(
            transport=ASGITransport(app=app),
            base_url="http://testserver",
        )

    async def asyncTearDown(self) -> None:
        await self.client.aclose()

    def test_catalog_covers_every_catalogued_major_with_a_standard(self) -> None:
        catalog = get_mentor_service()

        self.assertEqual(catalog.database_path, self.database_path)
        self.assertEqual(len(catalog.records), 491)
        self.assertEqual(catalog.standard_count, 124)
        self.assertTrue(
            all(record.standard.title for record in catalog.records)
        )
        self.assertTrue(
            all(record.knowledge.training_goal for record in catalog.records)
        )
        self.assertTrue(
            all(record.profile.suggestions for record in catalog.records)
        )
        self.assertTrue(
            all(
                bool(record.profile.id)
                for record in catalog.records
            )
        )

    def test_sqlite_persists_standards_and_generated_mentors(self) -> None:
        connection = sqlite3.connect(self.database_path)
        try:
            standard_count = connection.execute(
                "SELECT COUNT(*) FROM standards"
            ).fetchone()[0]
            mentor_count = connection.execute(
                "SELECT COUNT(*) FROM mentors"
            ).fetchone()[0]
            traced_mentors = connection.execute(
                """
                SELECT COUNT(*)
                FROM mentors AS m
                JOIN standards AS s ON s.id = m.standard_id
                WHERE m.standard_reference_json LIKE '%教学质量国家标准%'
                """
            ).fetchone()[0]
        finally:
            connection.close()

        self.assertEqual(standard_count, 124)
        self.assertEqual(mentor_count, 491)
        self.assertEqual(traced_mentors, 491)

    async def test_health_and_mentor_list(self) -> None:
        health = await self.client.get("/api/health")
        self.assertEqual(health.status_code, 200)
        self.assertTrue(health.json()["catalogReady"])

        response = await self.client.get("/api/mentors", params={"limit": 600})
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["count"], 491)
        first = payload["items"][0]
        self.assertTrue(first["className"])
        self.assertNotIn("standard", first)
        self.assertNotIn("majorCode", first)
        self.assertNotIn("标准", first["greeting"])
        self.assertTrue(
            all("标准" not in suggestion["prompt"] for suggestion in first["suggestions"])
        )

    async def test_mentor_detail_does_not_expose_internal_source(self) -> None:
        profile = get_mentor_service().records[0].profile
        response = await self.client.get(f"/api/mentors/{profile.id}")

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["id"], profile.id)
        self.assertNotIn("standard", payload)
        self.assertNotIn("附件7", payload["greeting"])

    async def test_generated_mentor_keeps_a_clean_public_profile(self) -> None:
        profile = get_mentor_service().records[0].profile
        response = await self.client.post(
            "/api/mentors/generate",
            json={
                "majorCode": profile.id,
                "name": "测试导师",
                "style": "案例诊断型",
            },
        )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["name"], "测试导师")
        self.assertEqual(payload["styleLabel"], "案例诊断型")
        self.assertNotIn("standard", payload)
        self.assertNotIn("标准", payload["personality"])

    async def test_chat_without_model_returns_clean_framework(self) -> None:
        profile = get_mentor_service().records[0].profile
        clean_environment = {
            key: value
            for key, value in os.environ.items()
            if key not in {"DEEPPROF_OPENAI_API_KEY", "OPENAI_API_KEY"}
        }

        with patch.dict(os.environ, clean_environment, clear=True):
            response = await self.client.post(
                "/api/chat",
                json={
                    "mentorId": profile.id,
                    "messages": [
                        {"role": "user", "content": "帮我梳理核心能力。"}
                    ],
                },
            )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(payload["mode"], "framework")
        self.assertTrue(payload["grounded"])
        self.assertNotIn("standard", payload)
        self.assertNotIn("标准", payload["content"])
        self.assertNotIn("附件7", payload["content"])

    def test_internal_prompt_is_clean_and_has_no_source_metadata(self) -> None:
        record = get_mentor_service().records[0]
        prompt = build_system_prompt(
            record.profile,
            record.standard,
            "帮我规划课程。",
        )

        self.assertNotIn("标准", prompt)
        self.assertNotIn("附件7", prompt)
        self.assertNotIn("第 259", prompt)
        self.assertNotIn("010101", prompt)

    def test_model_output_cannot_expose_the_internal_identifier(self) -> None:
        profile = get_mentor_service().records[0].profile
        content = _clean_public_content(
            "你好，我是林知远，你的哲学专业（010101）学习导师。",
            profile,
        )

        self.assertNotIn("010101", content)
        self.assertNotIn("专业代码", content)

    async def test_model_connection_endpoint(self) -> None:
        completion = SimpleNamespace(
            choices=[
                SimpleNamespace(
                    message=SimpleNamespace(content="OK")
                )
            ]
        )
        with patch("app.services.chat_service.AsyncOpenAI") as client_class:
            client = client_class.return_value
            client.chat.completions.create = AsyncMock(return_value=completion)
            response = await self.client.post(
                "/api/models/test",
                json={
                    "provider": "DeepSeek",
                    "baseUrl": "https://api.deepseek.com/v1",
                    "model": "deepseek-chat",
                    "apiKey": "sk-test",
                },
            )

        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["ok"])
        self.assertEqual(payload["model"], "deepseek-chat")
        self.assertNotIn("sk-test", response.text)

    async def test_model_connection_requires_api_key(self) -> None:
        clean_environment = {
            key: value
            for key, value in os.environ.items()
            if key not in {"DEEPPROF_OPENAI_API_KEY", "OPENAI_API_KEY"}
        }
        with patch.dict(os.environ, clean_environment, clear=True):
            response = await self.client.post(
                "/api/models/test",
                json={
                    "provider": "DeepSeek",
                    "baseUrl": "https://api.deepseek.com/v1",
                    "model": "deepseek-chat",
                },
            )

        self.assertEqual(response.status_code, 422)
        self.assertIn("API Key", response.json()["detail"])

    async def test_chat_stream_emits_deltas_and_metrics(self) -> None:
        async def chunks():
            for text in (
                "你好，",
                "我会先梳理知识主干，",
                "再给出可以执行的学习步骤。",
            ):
                yield SimpleNamespace(
                    choices=[
                        SimpleNamespace(
                            delta=SimpleNamespace(content=text)
                        )
                    ]
                )

        with patch("app.services.chat_service.AsyncOpenAI") as client_class:
            client = client_class.return_value
            client.chat.completions.create = AsyncMock(
                return_value=chunks()
            )
            response = await self.client.post(
                "/api/chat/stream",
                json={
                    "mentorId": get_mentor_service().records[0].profile.id,
                    "messages": [
                        {"role": "user", "content": "帮我规划学习。"}
                    ],
                    "modelConfig": {
                        "provider": "DeepSeek",
                        "baseUrl": "https://api.deepseek.com/v1",
                        "model": "deepseek-chat",
                        "apiKey": "sk-test",
                    },
                },
            )

        self.assertEqual(response.status_code, 200)
        events = [
            json.loads(line)
            for line in response.text.splitlines()
            if line.strip()
        ]
        deltas = [
            event["content"]
            for event in events
            if event["type"] == "delta"
        ]
        done = next(event for event in events if event["type"] == "done")

        self.assertTrue(deltas)
        self.assertIn("学习步骤", "".join(deltas))
        self.assertGreaterEqual(done["ttftMs"], 0)
        self.assertGreater(done["charsPerSecond"], 0)
        self.assertGreater(done["outputChars"], 0)

    async def test_conversations_are_saved_listed_and_deleted(self) -> None:
        await self.client.delete("/api/conversations")
        profile = get_mentor_service().records[0].profile
        first_messages = [
            {"role": "user", "content": "帮我规划这学期的学习。"},
            {
                "role": "assistant",
                "content": "先梳理知识主干，再安排每周练习。",
                "metrics": {
                    "ttftMs": 320,
                    "charsPerSecond": 128.4,
                    "outputChars": 18,
                },
            },
        ]

        created = await self.client.post(
            "/api/conversations",
            json={
                "mentorId": profile.id,
                "mentorName": profile.name,
                "messages": first_messages,
            },
        )
        self.assertEqual(created.status_code, 200)
        created_payload = created.json()
        conversation_id = created_payload["id"]
        self.assertEqual(created_payload["title"], "帮我规划这学期的学习。")
        self.assertEqual(created_payload["messageCount"], 2)
        self.assertEqual(
            created_payload["messages"][1]["metrics"]["ttftMs"],
            320,
        )

        listed = await self.client.get("/api/conversations")
        self.assertEqual(listed.status_code, 200)
        self.assertEqual(len(listed.json()["items"]), 1)
        self.assertEqual(listed.json()["items"][0]["id"], conversation_id)

        updated = await self.client.post(
            "/api/conversations",
            json={
                "conversationId": conversation_id,
                "mentorId": profile.id,
                "mentorName": profile.name,
                "messages": [
                    *first_messages,
                    {"role": "user", "content": "那第一步先做什么？"},
                    {
                        "role": "assistant",
                        "content": "先用一周整理课程目标与知识缺口。",
                    },
                ],
            },
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["id"], conversation_id)
        self.assertEqual(updated.json()["messageCount"], 4)

        detail = await self.client.get(
            f"/api/conversations/{conversation_id}"
        )
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(len(detail.json()["messages"]), 4)

        renamed = await self.client.patch(
            f"/api/conversations/{conversation_id}",
            json={"title": "本学期学习计划", "pinned": True},
        )
        self.assertEqual(renamed.status_code, 200)
        self.assertEqual(renamed.json()["title"], "本学期学习计划")
        self.assertTrue(renamed.json()["pinned"])

        connection = sqlite3.connect(self.database_path)
        try:
            conversation_count = connection.execute(
                "SELECT COUNT(*) FROM conversations"
            ).fetchone()[0]
            message_count = connection.execute(
                "SELECT COUNT(*) FROM conversation_messages"
            ).fetchone()[0]
        finally:
            connection.close()
        self.assertEqual(conversation_count, 1)
        self.assertEqual(message_count, 4)

        deleted_one = await self.client.delete(
            f"/api/conversations/{conversation_id}"
        )
        self.assertEqual(deleted_one.status_code, 200)
        self.assertEqual(deleted_one.json()["deleted"], 1)
        self.assertEqual(
            (await self.client.get("/api/conversations")).json()["items"],
            [],
        )

        replacement = await self.client.post(
            "/api/conversations",
            json={
                "mentorId": profile.id,
                "mentorName": profile.name,
                "messages": [
                    {"role": "user", "content": "再新建一段对话。"},
                    {"role": "assistant", "content": "可以，我们从目标开始。"},
                ],
            },
        )
        self.assertEqual(replacement.status_code, 200)
        deleted_all = await self.client.delete("/api/conversations")
        self.assertEqual(deleted_all.status_code, 200)
        self.assertEqual(deleted_all.json()["deleted"], 1)


if __name__ == "__main__":
    import unittest

    unittest.main()
