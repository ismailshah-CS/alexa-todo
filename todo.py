"""Local To-Do CLI & multi-provider notifier (Alexa Notify Me, Voice Monkey, Home Assistant)."""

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
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", str(BASE_DIR)))
if getattr(sys, "frozen", False):
    DATA_DIR = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "AlexaTodo"
    DATA_DIR.mkdir(parents=True, exist_ok=True)
else:
    DATA_DIR = BASE_DIR

ENV_PATH = DATA_DIR / ".env"
TODOS_JSON = DATA_DIR / "todos.json"
TODOS_MD = DATA_DIR / "todos.md"
NOTIFY_ME_URL = "https://api.notifymyecho.com/v1/NotifyMe"

CONFIG_KEYS = (
    "NOTIFY_ME_ACCESS_CODE",
    "VOICE_MONKEY_URL",
    "HA_URL",
    "HA_TOKEN",
    "HA_SERVICE",
    "HA_ENTITY_ID",
    "ENABLED_PROVIDERS",
)


def read_env_dict() -> dict[str, str]:
    """Read key=value pairs from .env without mutating os.environ."""
    values: dict[str, str] = {}
    if ENV_PATH.exists():
        for raw in ENV_PATH.read_text(encoding="utf-8").splitlines():
            line = raw.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            key, val = line.split("=", 1)
            values[key.strip()] = val.strip().strip('"').strip("'")
    for key in CONFIG_KEYS:
        env_val = os.environ.get(key, "").strip()
        if env_val:
            values[key] = env_val
    return values


def save_env_updates(updates: dict[str, str]) -> dict[str, str]:
    """Persist updated configuration keys to .env while preserving existing entries."""
    current = read_env_dict()
    for key, val in updates.items():
        cleaned = val.strip()
        if cleaned:
            current[key] = cleaned
        else:
            current.pop(key, None)
    lines = [f"{k}={v}" for k, v in current.items()]
    ENV_PATH.write_text(("\n".join(lines) + "\n") if lines else "", encoding="utf-8")
    return current


def load_access_code() -> str:
    """Load Notify Me access code from environment or local .env file."""
    code = read_env_dict().get("NOTIFY_ME_ACCESS_CODE", "").strip()
    if code:
        return code
    raise RuntimeError("NOTIFY_ME_ACCESS_CODE not found in environment or .env")


def get_enabled_providers(cfg: dict[str, str] | None = None) -> list[str]:
    """Return active provider IDs, defaulting to configured providers."""
    data = cfg if cfg is not None else read_env_dict()
    raw = data.get("ENABLED_PROVIDERS", "").strip()
    if raw:
        return [p.strip() for p in raw.split(",") if p.strip()]
    active: list[str] = []
    if data.get("NOTIFY_ME_ACCESS_CODE"):
        active.append("notify_me")
    if data.get("VOICE_MONKEY_URL"):
        active.append("voice_monkey")
    if data.get("HA_URL") and data.get("HA_TOKEN"):
        active.append("home_assistant")
    return active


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


def _post_json(url: str, payload: dict, extra_headers: dict[str, str] | None = None) -> dict:
    """Send an HTTP POST JSON request and return status + response text."""
    headers = {"Content-Type": "application/json"}
    if extra_headers:
        headers.update(extra_headers)
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers=headers,
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=15) as resp:
            return {"status": resp.status, "body": resp.read().decode("utf-8", errors="replace")}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"HTTP {exc.code}: {err_body}") from exc
    except urllib.error.URLError as exc:
        raise RuntimeError(f"Connection failed: {exc.reason}") from exc


def send_alexa_notification(message: str) -> dict:
    """Send a notification message to Amazon Echo via Thomptronics Notify Me API."""
    access_code = load_access_code()
    return _post_json(NOTIFY_ME_URL, {"notification": message, "accessCode": access_code})


def send_voice_monkey(message: str, cfg: dict[str, str] | None = None) -> dict:
    """Trigger a spoken Alexa announcement via Voice Monkey inbound webhook."""
    data = cfg if cfg is not None else read_env_dict()
    url = data.get("VOICE_MONKEY_URL", "").strip()
    if not url:
        raise RuntimeError("VOICE_MONKEY_URL not configured in .env")
    return _post_json(url, {"message": message})


def send_home_assistant(message: str, cfg: dict[str, str] | None = None) -> dict:
    """Send a notification via Home Assistant REST API (/api/services/...)."""
    data = cfg if cfg is not None else read_env_dict()
    base_url = data.get("HA_URL", "").strip().rstrip("/")
    token = data.get("HA_TOKEN", "").strip()
    if not base_url or not token:
        raise RuntimeError("HA_URL and HA_TOKEN must both be configured in .env")
    service = (data.get("HA_SERVICE", "").strip() or "persistent_notification/create").strip("/")
    if "/" not in service:
        raise RuntimeError("HA_SERVICE must be 'domain/service', e.g. notify/alexa_media")
    payload: dict = {"message": message, "title": "Alexa Todo"}
    entity_id = data.get("HA_ENTITY_ID", "").strip()
    if entity_id:
        payload["target"] = [e.strip() for e in entity_id.split(",") if e.strip()]
    return _post_json(
        f"{base_url}/api/services/{service}",
        payload,
        extra_headers={"Authorization": f"Bearer {token}"},
    )


def send_via_provider(provider: str, message: str, cfg: dict[str, str] | None = None) -> dict:
    """Dispatch a notification through a named provider."""
    if provider == "notify_me":
        return send_alexa_notification(message)
    if provider == "voice_monkey":
        return send_voice_monkey(message, cfg=cfg)
    if provider == "home_assistant":
        return send_home_assistant(message, cfg=cfg)
    raise ValueError(f"Unknown provider: {provider}")


def notify_all(message: str) -> list[dict]:
    """Dispatch a message to all enabled providers without failing on a single provider error."""
    cfg = read_env_dict()
    results: list[dict] = []
    for provider in get_enabled_providers(cfg):
        try:
            res = send_via_provider(provider, message, cfg=cfg)
            results.append({"provider": provider, "ok": True, **res})
        except Exception as exc:  # noqa: BLE001
            results.append({"provider": provider, "ok": False, "error": str(exc)})
    return results


def cmd_add(text: str, silent: bool = False, due_spec: str | None = None) -> list[dict]:
    """Add a task to the local list (with optional timer) and notify enabled providers."""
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
    if silent:
        return []
    msg = f"Added to your to-do list: {cleaned}"
    if due_at:
        msg += f" (reminder at {datetime.fromisoformat(due_at).strftime('%H:%M')})"
    results = notify_all(msg)
    for res in results:
        if res["ok"]:
            print(f"{res['provider']} notified (HTTP {res['status']}): {res['body']}")
        else:
            print(f"{res['provider']} error: {res['error']}")
    return results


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
        notify_all(f"Completed task: {text}")


def cmd_toggle(index: int) -> dict:
    """Toggle completion status for a 1-based task index."""
    items, pos = _load_checked_index(index)
    items[pos]["done"] = not bool(items[pos].get("done"))
    if items[pos]["done"]:
        items[pos]["completed_at"] = datetime.now().isoformat(timespec="seconds")
    else:
        items[pos].pop("completed_at", None)
    save_todos(items)
    return items[pos]


def cmd_remove(index: int) -> None:
    """Remove a 1-based task from the list."""
    items, pos = _load_checked_index(index)
    removed = items.pop(pos)
    save_todos(items)
    print(f"Removed #{index}: {removed['text']}")


def cmd_check_due(now: datetime | None = None) -> int:
    """Notify enabled providers for any uncompleted tasks whose timer has expired."""
    current = now or datetime.now()
    items = load_todos()
    sent_count = 0
    for item in items:
        if item.get("done") or item.get("reminded") or not item.get("due_at"):
            continue
        if datetime.fromisoformat(item["due_at"]) <= current:
            results = notify_all(f"Missed task reminder: {item['text']}")
            if any(r["ok"] for r in results) or not results:
                item["reminded"] = True
                item["reminded_at"] = current.isoformat(timespec="seconds")
                sent_count += 1
                print(f"Reminded: {item['text']}")
    if sent_count:
        save_todos(items)
    return sent_count


def cmd_list() -> None:
    """Print all tasks."""
    items = load_todos()
    if not items:
        print("No tasks yet.")
        return
    for idx, item in enumerate(items, start=1):
        box = "[x]" if item.get("done") else "[ ]"
        print(f"{idx}. {box} {item['text']}{format_due_badge(item)}")


def launch_desktop_ui() -> None:
    """Launch the Fluent desktop UI (app.py or frozen exe)."""
    if getattr(sys, "frozen", False):
        subprocess.Popen([sys.executable], cwd=str(DATA_DIR))
        return
    app_path = BASE_DIR / "app.py"
    exe = Path(sys.executable).with_name("pythonw.exe")
    launcher = str(exe if exe.exists() else sys.executable)
    subprocess.Popen([launcher, str(app_path)], cwd=str(BASE_DIR))


def main() -> None:
    parser = argparse.ArgumentParser(description="Manage local to-do list and notify Alexa / Home Assistant.")
    sub = parser.add_subparsers(dest="command", required=True)

    p_add = sub.add_parser("add", help="Add a new task and notify enabled providers")
    p_add.add_argument("text", help="Task description")
    p_add.add_argument("--in", dest="due_spec", help="Optional timer (e.g. 30m, 1h, 21:30)")
    p_add.add_argument("--no-notify", action="store_true", help="Skip sending notifications")

    p_done = sub.add_parser("done", help="Mark a task completed by number")
    p_done.add_argument("index", type=int, help="1-based task number")
    p_done.add_argument("--notify", action="store_true", help="Notify providers on completion")

    p_remove = sub.add_parser("remove", help="Delete a task by number")
    p_remove.add_argument("index", type=int, help="1-based task number")

    p_notify = sub.add_parser("notify", help="Send a direct notification to enabled providers")
    p_notify.add_argument("message", help="Notification text")

    sub.add_parser("list", help="List all tasks")
    sub.add_parser("check-due", help="Send alerts for missed/expired timers")
    sub.add_parser("ui", help="Open the desktop app UI")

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
        for res in notify_all(args.message.strip()):
            status = f"HTTP {res['status']}" if res["ok"] else res["error"]
            print(f"{res['provider']}: {status}")
    elif args.command == "list":
        cmd_list()
    elif args.command == "check-due":
        cmd_check_due()
    elif args.command == "ui":
        launch_desktop_ui()


if __name__ == "__main__":
    main()
