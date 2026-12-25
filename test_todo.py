"""Unit tests for todo.py (uses a temporary directory and mocked HTTP)."""

from __future__ import annotations

import json
import tempfile
import unittest
from datetime import datetime, timedelta
from pathlib import Path
from unittest import mock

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

    def test_add_done_remove_and_notify(self) -> None:
        with mock.patch("urllib.request.urlopen", return_value=FakeResponse(202, '{"sent":{"notification":"ok"}}')) as m_open:
            todo.cmd_add("Practice Foundry lab")
            self.assertEqual(m_open.call_count, 1)
            req = m_open.call_args[0][0]
            payload = json.loads(req.data.decode("utf-8"))
            self.assertEqual(payload["accessCode"], "nmac.TESTCODE123")
            self.assertIn("Practice Foundry lab", payload["notification"])

        items = todo.load_todos()
        self.assertEqual(len(items), 1)
        self.assertFalse(items[0]["done"])
        self.assertIn("- [ ] 1. Practice Foundry lab", todo.TODOS_MD.read_text(encoding="utf-8"))

        todo.cmd_done(1, notify=False)
        self.assertTrue(todo.load_todos()[0]["done"])
        self.assertIn("- [x] 1. Practice Foundry lab", todo.TODOS_MD.read_text(encoding="utf-8"))

        todo.cmd_remove(1)
        self.assertEqual(todo.load_todos(), [])

    def test_empty_task_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            todo.cmd_add("   ", silent=True)

    def test_invalid_index_rejected(self) -> None:
        with self.assertRaises(SystemExit):
            todo.cmd_done(99)
        with self.assertRaises(SystemExit):
            todo.cmd_remove(1)

    def test_save_access_code_creates_env(self) -> None:
        import importlib.util

        spec = importlib.util.spec_from_file_location("popup_mod", Path(self.orig_paths[0]) / "popup.pyw")
        popup_mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(popup_mod)

        self.env.unlink()
        with self.assertRaises(RuntimeError):
            todo.load_access_code()
        popup_mod.save_access_code("  nmac.NEWKEY999  ")
        self.assertEqual(todo.load_access_code(), "nmac.NEWKEY999")

    def test_parse_due_spec_and_check_due(self) -> None:
        base = datetime(2026, 12, 25, 21, 0, 0)
        self.assertEqual(todo.parse_due_spec("No timer", now=base), None)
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

        items = todo.load_todos()
        self.assertTrue(items[0]["reminded"])
        self.assertFalse(items[3]["reminded"])


if __name__ == "__main__":
    unittest.main()
