"""Unit tests for todo.py and app.py (uses a temporary directory and mocked HTTP)."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

import app
import popup
import todo


class FakeResponse:
    def __init__(self, status: int, body: str) -> None:
        self.status = status
        self._body = body.encode("utf-8")

    def read(self) -> bytes:
        return self._body

    def __enter__(self) -> "FakeResponse":
        return self

    def __exit__(self, *args: object) -> None:
        return None


class TodoTests(unittest.TestCase):
    def setUp(self) -> None:
        self.tmp = tempfile.TemporaryDirectory()
        self.root = Path(self.tmp.name)
        self.env = self.root / ".env"
        self.env.write_text("NOTIFY_ME_ACCESS_CODE=nmac.TESTCODE123\n", encoding="utf-8")
        self.orig_paths = (todo.BASE_DIR, todo.ENV_PATH, todo.TODOS_JSON, todo.TODOS_MD)
        todo.BASE_DIR = self.root
        todo.ENV_PATH = self.env
        todo.TODOS_JSON = self.root / "todos.json"
        todo.TODOS_MD = self.root / "todos.md"

    def tearDown(self) -> None:
        todo.BASE_DIR, todo.ENV_PATH, todo.TODOS_JSON, todo.TODOS_MD = self.orig_paths
        self.tmp.cleanup()

    def test_add_toggle_done_remove_and_notify(self) -> None:
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(202, '{"sent":{"notification":"ok"}}')) as m_open:
            todo.cmd_add("Practice Foundry lab")
            self.assertEqual(m_open.call_count, 1)
            req = m_open.call_args[0][0]
            payload = json.loads(req.data.decode("utf-8"))
            self.assertEqual(payload["accessCode"], "nmac.TESTCODE123")
            self.assertIn("Practice Foundry lab", payload["notification"])

        toggled = todo.cmd_toggle(1)
        self.assertTrue(toggled["done"])
        toggled_back = todo.cmd_toggle(1)
        self.assertFalse(toggled_back["done"])

        todo.cmd_done(1, notify=False)
        self.assertTrue(todo.load_todos()[0]["done"])
        self.assertIn("- [x] 1. Practice Foundry lab", todo.TODOS_MD.read_text(encoding="utf-8"))

        todo.cmd_remove(1)
        self.assertEqual(todo.load_todos(), [])

    def test_empty_and_invalid_index_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            todo.cmd_add("   ", silent=True)
        with self.assertRaises(SystemExit):
            todo.cmd_done(99)
        with self.assertRaises(SystemExit):
            todo.cmd_remove(1)

    def test_save_access_code_creates_env(self) -> None:
        self.env.unlink()
        popup.save_access_code("  nmac.NEWKEY999  ")
        self.assertEqual(todo.read_env_dict()["NOTIFY_ME_ACCESS_CODE"], "nmac.NEWKEY999")

    def test_parse_due_spec_and_check_due(self) -> None:
        base = datetime(2026, 12, 25, 21, 0, 0)
        self.assertIsNone(todo.parse_due_spec("No timer", now=base))
        self.assertEqual(todo.parse_due_spec("30m", now=base), "2026-12-25T21:30:00")
        self.assertEqual(todo.parse_due_spec("2h", now=base), "2026-12-25T23:00:00")
        self.assertEqual(todo.parse_due_spec("22:15", now=base), "2026-12-25T22:15:00")
        self.assertEqual(todo.parse_due_spec("20:00", now=base), "2026-12-26T20:00:00")
        self.assertEqual(todo.parse_due_spec("Tomorrow 09:00", now=base), "2026-12-26T09:00:00")

        todo.save_todos(
            [
                {"text": "Overdue open task", "done": False, "due_at": (base - timedelta(minutes=5)).isoformat(), "reminded": False},
                {"text": "Overdue already done", "done": True, "due_at": (base - timedelta(minutes=5)).isoformat(), "reminded": False},
                {"text": "Already reminded", "done": False, "due_at": (base - timedelta(minutes=5)).isoformat(), "reminded": True},
                {"text": "Future task", "done": False, "due_at": (base + timedelta(minutes=15)).isoformat(), "reminded": False},
            ]
        )

        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(202, '{"sent":{"notification":"ok"}}')) as m_open:
            sent = todo.cmd_check_due(now=base)
            self.assertEqual(sent, 1)
            self.assertEqual(m_open.call_count, 1)
            payload = json.loads(m_open.call_args[0][0].data.decode("utf-8"))
            self.assertIn("Overdue open task", payload["notification"])

        self.assertTrue(todo.load_todos()[0]["reminded"])

    def test_multi_provider_voice_monkey_and_home_assistant(self) -> None:
        todo.save_env_updates(
            {
                "VOICE_MONKEY_URL": "https://api-v3.voicemonkey.io/catch/user/tok123",
                "HA_URL": "http://homeassistant.local:8123",
                "HA_TOKEN": "ha_secret_token_9999",
                "HA_SERVICE": "notify/alexa_media",
                "HA_ENTITY_ID": "media_player.echo_dot",
                "ENABLED_PROVIDERS": "notify_me,voice_monkey,home_assistant",
            }
        )

        state = app.build_state_payload()
        self.assertEqual(state["enabled_providers"], ["notify_me", "voice_monkey", "home_assistant"])
        self.assertNotIn("ha_secret_token_9999", json.dumps(state))
        self.assertNotIn("TESTCODE123", json.dumps(state))

        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(200, "{}")) as m_open:
            results = todo.notify_all("Ping all")
            self.assertEqual(len(results), 3)
            self.assertTrue(all(r["ok"] for r in results))
            ha_req = m_open.call_args_list[2][0][0]
            self.assertEqual(ha_req.full_url, "http://homeassistant.local:8123/api/services/notify/alexa_media")
            self.assertEqual(ha_req.headers["Authorization"], "Bearer ha_secret_token_9999")
            ha_body = json.loads(ha_req.data.decode("utf-8"))
            self.assertEqual(ha_body["target"], ["media_player.echo_dot"])


if __name__ == "__main__":
    unittest.main()
