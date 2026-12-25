"""Local To-Do CLI that syncs tasks to todos.json/todos.md and notifies Alexa via Notify Me."""

from __future__ import annotations

import argparse
import json
import os
import re
import subprocess
import sys
import urllib.error
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
ENV_PATH = BASE_DIR / ".env"
TODOS_JSON = BASE_DIR / "todos.json"
TODOS_MD = BASE_DIR / "todos.md"
NOTIFY_URL = "https://api.notifymyecho.com/v1/NotifyMe"


def load_access_code() -> str:
    """Load Notify Me access code from environment or local .env file."""
    code = os.environ.get("NOTIFY_ME_ACCESS_CODE", "").strip()
    if code:
        return code
    if ENV_PATH.exists():
        for line in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            if key.strip() == "NOTIFY_ME_ACCESS_CODE":
                return val.strip().strip('"').strip("'")
    raise RuntimeError("NOTIFY_ME_ACCESS_CODE not found in environment or .env")


def load_todos() -> list[dict]:
    """Load saved to-do items from todos.json."""
    if not TODOS_JSON.exists():
        return []
    return json.loads(TODOS_JSON.read_text(encoding="utf-8"))


def format_due_badge(item: dict) -> str:
    """Return a short timer tag if a task has a due timestamp."""
    due = item.get("due_at")
    if not due:
        return ""
    dt = datetime.fromisoformat(due)
    status = "reminded" if item.get("reminded") else "due"
    return f" ({status} {dt.strftime('%b %d %H:%M')})"


def save_todos(items: list[dict]) -> None:
    """Persist to-do items to JSON and render a readable Markdown checklist."""
    TODOS_JSON.write_text(json.dumps(items, indent=2) + "\n", encoding="utf-8")
    lines = ["# Laptop & Alexa To-Do List", ""]
    if not items:
        lines.append("_No tasks yet._")
    else:
        for idx, item in enumerate(items, start=1):
            mark = "x" if item.get("done") else " "
            lines.append(f"- [{mark}] {idx}. {item['text']}{format_due_badge(item)}")
    TODOS_MD.write_text("\n".join(lines) + "\n", encoding="utf-8")


def parse_due_spec(spec: str | None, now: datetime | None = None) -> str | None:
    """Parse timer text like '30m', '2h', '21:45', or 'tomorrow 09:00' into ISO format."""
    raw = (spec or "").strip()
    if not raw or raw.lower() in {"none", "no timer"}:
        return None
    base = now or datetime.now()
    lower = raw.lower()

    rel = re.fullmatch(r"(\d+)\s*(m|min|mins|minute|minutes|h|hr|hrs|hour|hours)", lower)
    if rel:
        val = int(rel.group(1))
        unit = rel.group(2)
        delta = timedelta(minutes=val) if unit.startswith("m") else timedelta(hours=val)
        return (base + delta).replace(microsecond=0).isoformat()

    tmrw = re.fullmatch(r"tomorrow\s+(\d{1,2}):(\d{2})", lower)
    if tmrw:
        hh, mm = int(tmrw.group(1)), int(tmrw.group(2))
        target = (base + timedelta(days=1)).replace(hour=hh, minute=mm, second=0, microsecond=0)
        return target.isoformat()

    clock = re.fullmatch(r"(\d{1,2}):(\d{2})", lower)
    if clock:
        hh, mm = int(clock.group(1)), int(clock.group(2))
        target = base.replace(hour=hh, minute=mm, second=0, microsecond=0)
        if target <= base:
            target += timedelta(days=1)
        return target.isoformat()

    try:
        return datetime.fromisoformat(raw).replace(microsecond=0).isoformat()
    except ValueError as exc:
        raise SystemExit(
            f"Unsupported timer '{raw}'. Use e.g. 15m, 1h, 21:30, or 'tomorrow 09:00'."
        ) from exc


def send_alexa_notification(message: str) -> dict:
    """Send a notification message to Amazon Echo via Thomptronics Notify Me API."""
    access_code = load_access_code()
    payload = json.dumps({"notification": message, "accessCode": access_code}).encode("utf-8")
    req = urllib.request.Request(
        NOTIFY_URL,
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            body = resp.read().decode("utf-8", errors="replace")
            return {"status": resp.status, "body": body}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Notify Me API error {exc.code}: {err_body}") from exc


def cmd_add(text: str, silent: bool = False, due_spec: str | None = None) -> None:
    """Add a task to the local list (with optional timer) and send an Alexa notification."""
    cleaned = text.strip()
    if not cleaned:
        raise SystemExit("Task text cannot be empty.")
    due_at = parse_due_spec(due_spec)
    items = load_todos()
    entry: dict = {
        "text": cleaned,
        "done": False,
        "created_at": datetime.now().isoformat(timespec="seconds"),
    }
    if due_at:
        entry["due_at"] = due_at
        entry["reminded"] = False
    items.append(entry)
    save_todos(items)
    print(f"Added #{len(items)}: {cleaned}{format_due_badge(entry)}")
    if not silent:
        msg = f"Added to your to-do list: {cleaned}"
        if due_at:
            msg += f" (reminder at {datetime.fromisoformat(due_at).strftime('%H:%M')})"
        res = send_alexa_notification(msg)
        print(f"Alexa notified (HTTP {res['status']}): {res['body']}")


def cmd_check_due(now: datetime | None = None) -> int:
    """Notify Alexa for any uncompleted tasks whose timer has expired."""
    current = now or datetime.now()
    items = load_todos()
    sent_count = 0
    for item in items:
        if item.get("done") or item.get("reminded") or not item.get("due_at"):
            continue
        if datetime.fromisoformat(item["due_at"]) <= current:
            send_alexa_notification(f"Missed task reminder: {item['text']}")
            item["reminded"] = True
            item["reminded_at"] = current.isoformat(timespec="seconds")
            sent_count += 1
            print(f"Reminded: {item['text']}")
    if sent_count:
        save_todos(items)
    return sent_count


def _load_checked_index(index: int) -> tuple[list[dict], int]:
    """Load tasks and validate a 1-based index, returning (items, zero_based_idx)."""
    items = load_todos()
    if index < 1 or index > len(items):
        raise SystemExit(f"Invalid task number {index}. Valid range: 1..{len(items)}")
    return items, index - 1


def cmd_done(index: int, notify: bool = False) -> None:
    """Mark a 1-based task index as completed."""
    items, pos = _load_checked_index(index)
    items[pos]["done"] = True
    items[pos]["completed_at"] = datetime.now().isoformat(timespec="seconds")
    save_todos(items)
    text = items[pos]["text"]
    print(f"Completed #{index}: {text}")
    if notify:
        res = send_alexa_notification(f"Completed task: {text}")
        print(f"Alexa notified (HTTP {res['status']}): {res['body']}")


def cmd_remove(index: int) -> None:
    """Remove a 1-based task from the list."""
    items, pos = _load_checked_index(index)
    removed = items.pop(pos)
    save_todos(items)
    print(f"Removed #{index}: {removed['text']}")


def cmd_list() -> None:
    """Print all tasks."""
    items = load_todos()
    if not items:
        print("No tasks yet.")
        return
    for idx, item in enumerate(items, start=1):
        box = "[x]" if item.get("done") else "[ ]"
        print(f"{idx}. {box} {item['text']}{format_due_badge(item)}")


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage local to-do list and notify Alexa.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task and notify Alexa")
    p_add.add_argument("text", help="Task description")
    p_add.add_argument("--in", dest="due_spec", help="Optional timer (e.g. 30m, 1h, 21:30)")
    p_add.add_argument("--no-notify", action="store_true", help="Skip sending Alexa notification")

    p_done = sub.add_parser("done", help="Mark a task completed by number")
    p_done.add_argument("index", type=int, help="1-based task number")
    p_done.add_argument("--notify", action="store_true", help="Notify Alexa on completion")

    p_remove = sub.add_parser("remove", help="Delete a task by number")
    p_remove.add_argument("index", type=int, help="1-based task number")

    p_notify = sub.add_parser("notify", help="Send a direct notification to Alexa")
    p_notify.add_argument("message", help="Notification text")

    sub.add_parser("list", help="List all tasks")
    sub.add_parser("check-due", help="Send Echo alerts for missed/expired timers")
    sub.add_parser("ui", help="Open the desktop quick-add popup")

    args = parser.parse_args()
    if args.command == "add":
        cmd_add(args.text, silent=args.no_notify, due_spec=args.due_spec)
    elif args.command == "done":
        cmd_done(args.index, notify=args.notify)
    elif args.command == "remove":
        cmd_remove(args.index)
    elif args.command == "notify":
        if not args.message.strip():
            raise SystemExit("Notification message cannot be empty.")
        res = send_alexa_notification(args.message.strip())
        print(f"Alexa notified (HTTP {res['status']}): {res['body']}")
    elif args.command == "list":
        cmd_list()
    elif args.command == "check-due":
        cmd_check_due()
    elif args.command == "ui":
        popup_path = BASE_DIR / "popup.pyw"
        exe = Path(sys.executable).with_name("pythonw.exe")
        launcher = str(exe if exe.exists() else sys.executable)
        subprocess.Popen([launcher, str(popup_path)], cwd=str(BASE_DIR))


if __name__ == "__main__":
    main()
