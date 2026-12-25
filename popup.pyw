"""Launcher shim for backward compatibility; starts the Fluent desktop app."""

from __future__ import annotations

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import app
import todo


def save_access_code(code: str) -> None:
    """Persist NOTIFY_ME_ACCESS_CODE to .env (kept for compatibility)."""
    todo.save_env_updates({"NOTIFY_ME_ACCESS_CODE": code})


if __name__ == "__main__":
    app.main()
