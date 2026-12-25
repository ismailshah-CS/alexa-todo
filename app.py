"""Local Windows Fluent desktop app server, CLI router, and Edge app-window launcher."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import threading
import time
import webbrowser
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from urllib.parse import urlparse

BASE_DIR = Path(__file__).resolve().parent
RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", str(BASE_DIR)))
UI_HTML = RESOURCE_DIR / "ui" / "index.html"
ICON_PNG = RESOURCE_DIR / "assets" / "app-icon.png"
ICON_ICO = RESOURCE_DIR / "assets" / "app-icon.ico"

sys.path.insert(0, str(BASE_DIR))
import todo  # noqa: E402


def _mask_secret(val: str) -> str:
    """Return a masked preview of a saved secret without exposing the full value."""
    if not val:
        return ""
    if len(val) <= 8:
        return "*" * len(val)
    return f"{val[:5]}••••{val[-4:]}"


def build_state_payload() -> dict:
    """Assemble safe UI state (tasks + non-secret/masked provider config)."""
    cfg = todo.read_env_dict()
    enabled = todo.get_enabled_providers(cfg)
    return {
        "tasks": todo.load_todos(),
        "enabled_providers": enabled,
        "data_dir": str(todo.DATA_DIR),
        "providers": {
            "notify_me": {
                "enabled": "notify_me" in enabled,
                "configured": bool(cfg.get("NOTIFY_ME_ACCESS_CODE")),
                "masked_code": _mask_secret(cfg.get("NOTIFY_ME_ACCESS_CODE", "")),
            },
            "voice_monkey": {
                "enabled": "voice_monkey" in enabled,
                "configured": bool(cfg.get("VOICE_MONKEY_URL")),
                "masked_url": _mask_secret(cfg.get("VOICE_MONKEY_URL", "")),
            },
            "home_assistant": {
                "enabled": "home_assistant" in enabled,
                "configured": bool(cfg.get("HA_URL") and cfg.get("HA_TOKEN")),
                "url": cfg.get("HA_URL", ""),
                "service": cfg.get("HA_SERVICE", "persistent_notification/create"),
                "entity_id": cfg.get("HA_ENTITY_ID", ""),
                "masked_token": _mask_secret(cfg.get("HA_TOKEN", "")),
            },
        },
    }


class AppHandler(BaseHTTPRequestHandler):
    """Serve the Fluent UI, icon assets, and JSON REST endpoints on localhost."""

    protocol_version = "HTTP/1.1"

    def log_message(self, format: str, *args: object) -> None:
        return

    def _send_bytes(self, status: int, content_type: str, data: bytes) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(data)

    def _send_json(self, status: int, data: dict) -> None:
        self._send_bytes(
            status,
            "application/json; charset=utf-8",
            json.dumps(data).encode("utf-8"),
        )

    def _read_json_body(self) -> dict:
        length = int(self.headers.get("Content-Length", "0"))
        if length <= 0:
            return {}
        return json.loads(self.rfile.read(length).decode("utf-8"))

    def do_GET(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        if parsed.path in {"/", "/index.html"}:
            self._send_bytes(HTTPStatus.OK, "text/html; charset=utf-8", UI_HTML.read_bytes())
            return
        if parsed.path == "/assets/app-icon.png" and ICON_PNG.is_file():
            self._send_bytes(HTTPStatus.OK, "image/png", ICON_PNG.read_bytes())
            return
        if parsed.path in {"/favicon.ico", "/assets/app-icon.ico"} and ICON_ICO.is_file():
            self._send_bytes(HTTPStatus.OK, "image/x-icon", ICON_ICO.read_bytes())
            return
        if parsed.path == "/api/state":
            self._send_json(HTTPStatus.OK, build_state_payload())
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

    def do_POST(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        try:
            body = self._read_json_body()
            if parsed.path == "/api/tasks":
                text = str(body.get("text", "")).strip()
                due_spec = str(body.get("due_spec", "")).strip() or None
                silent = bool(body.get("silent", False))
                results = todo.cmd_add(text, silent=silent, due_spec=due_spec)
                self._send_json(
                    HTTPStatus.OK,
                    {"state": build_state_payload(), "results": results},
                )
                return

            m_toggle = re.fullmatch(r"/api/tasks/(\d+)/toggle", parsed.path)
            if m_toggle:
                todo.cmd_toggle(int(m_toggle.group(1)))
                self._send_json(HTTPStatus.OK, {"state": build_state_payload()})
                return

            if parsed.path == "/api/check-due":
                sent = todo.cmd_check_due()
                self._send_json(
                    HTTPStatus.OK,
                    {"sent": sent, "state": build_state_payload()},
                )
                return

            if parsed.path == "/api/providers":
                updates: dict[str, str] = {}
                for key in (
                    "NOTIFY_ME_ACCESS_CODE",
                    "VOICE_MONKEY_URL",
                    "HA_URL",
                    "HA_TOKEN",
                    "HA_SERVICE",
                    "HA_ENTITY_ID",
                ):
                    if key in body and body[key] is not None:
                        val = str(body[key]).strip()
                        if key in {"NOTIFY_ME_ACCESS_CODE", "VOICE_MONKEY_URL", "HA_TOKEN"} and not val:
                            continue
                        updates[key] = val
                if "enabled_providers" in body and isinstance(body["enabled_providers"], list):
                    cleaned = [str(p).strip() for p in body["enabled_providers"] if str(p).strip()]
                    updates["ENABLED_PROVIDERS"] = ",".join(cleaned)
                todo.save_env_updates(updates)
                self._send_json(HTTPStatus.OK, {"state": build_state_payload()})
                return

            m_test = re.fullmatch(r"/api/providers/([a-z_]+)/test", parsed.path)
            if m_test:
                provider = m_test.group(1)
                res = todo.send_via_provider(
                    provider,
                    f"Test alert from Alexa Todo PC App ({provider.replace('_', ' ')}).",
                )
                self._send_json(HTTPStatus.OK, {"ok": True, "result": res})
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
        except SystemExit as err:
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
        except Exception as exc:  # noqa: BLE001
            self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(exc)})

    def do_DELETE(self) -> None:  # noqa: N802
        parsed = urlparse(self.path)
        m_del = re.fullmatch(r"/api/tasks/(\d+)", parsed.path)
        if m_del:
            try:
                todo.cmd_remove(int(m_del.group(1)))
                self._send_json(HTTPStatus.OK, {"state": build_state_payload()})
            except SystemExit as err:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": str(err)})
            return
        self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})


def find_edge_exe() -> str | None:
    """Locate Microsoft Edge on Windows for native frameless app-window mode."""
    candidates = [
        Path(os.environ.get("ProgramFiles(x86)", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("ProgramFiles", "")) / "Microsoft/Edge/Application/msedge.exe",
        Path(os.environ.get("LocalAppData", "")) / "Microsoft/Edge/Application/msedge.exe",
    ]
    for path in candidates:
        if path.is_file():
            return str(path)
    return None


def ensure_background_integration() -> None:
    """In standalone/portable mode, register Desktop shortcut & 1-min timer task silently."""
    if os.name != "nt":
        return
    is_frozen = getattr(sys, "frozen", False)
    portable_pw = BASE_DIR / "runtime" / "pythonw.exe"
    if not is_frozen and not portable_pw.is_file():
        return

    flags = getattr(subprocess, "CREATE_NO_WINDOW", 0)
    if is_frozen:
        task_cmd = f'"{sys.executable}" check-due'
        sc_target = str(sys.executable)
        sc_args = ""
    else:
        todo_py = BASE_DIR / "todo.py"
        task_cmd = f'"{portable_pw}" "{todo_py}" check-due'
        sc_target = str(portable_pw)
        sc_args = f'"{BASE_DIR / "app.py"}"'

    try:
        subprocess.run(
            ["schtasks", "/Create", "/F", "/SC", "MINUTE", "/MO", "1", "/TN", "AlexaTodoReminder", "/TR", task_cmd],
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
            creationflags=flags,
        )
    except Exception:  # noqa: BLE001
        pass

    # Create Desktop shortcut if missing in portable mode
    if not is_frozen:
        icon_arg = str(ICON_ICO) if ICON_ICO.is_file() else ""
        ps_script = (
            '$W=New-Object -ComObject WScript.Shell;'
            'foreach($d in @([Environment]::GetFolderPath("Desktop"),(Join-Path $env:USERPROFILE "Desktop"))|Select -Unique){'
            'if(Test-Path $d){$p=Join-Path $d "Alexa Todo.lnk";'
            'if(-not (Test-Path $p)){$s=$W.CreateShortcut($p);'
            f'$s.TargetPath="{sc_target}";$s.Arguments=\'{sc_args}\';$s.WorkingDirectory="{BASE_DIR}";'
            + (f'$s.IconLocation="{icon_arg}";' if icon_arg else "")
            + '$s.Save()}}}'
        )
        try:
            subprocess.run(
                ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
                stdout=subprocess.DEVNULL,
                stderr=subprocess.DEVNULL,
                creationflags=flags,
            )
        except Exception:  # noqa: BLE001
            pass


def _due_poll_loop(stop_event: threading.Event) -> None:
    """Background loop checking expired task timers every 30s while app is open."""
    while not stop_event.wait(30):
        try:
            todo.cmd_check_due()
        except Exception:  # noqa: BLE001
            pass


def main() -> None:
    if len(sys.argv) > 1:
        todo.main()
        return

    ensure_background_integration()
    server = ThreadingHTTPServer(("127.0.0.1", 0), AppHandler)
    port = server.server_address[1]
    url = f"http://127.0.0.1:{port}/"

    stop_event = threading.Event()
    threading.Thread(target=server.serve_forever, daemon=True).start()
    threading.Thread(target=_due_poll_loop, args=(stop_event,), daemon=True).start()

    edge = find_edge_exe()
    if edge:
        profile_dir = Path(os.environ.get("LocalAppData", str(BASE_DIR))) / "AlexaTodoAppProfile"
        profile_dir.mkdir(parents=True, exist_ok=True)
        proc = subprocess.Popen(
            [
                edge,
                f"--app={url}",
                "--window-size=960,680",
                f"--user-data-dir={profile_dir}",
                "--no-first-run",
                "--no-default-browser-check",
            ]
        )
        proc.wait()
        stop_event.set()
        server.shutdown()
        return

    webbrowser.open(url)
    try:
        while True:
            time.sleep(1)
    except KeyboardInterrupt:
        stop_event.set()
        server.shutdown()


if __name__ == "__main__":
    main()
