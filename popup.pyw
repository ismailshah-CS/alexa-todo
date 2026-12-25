"""Minimal quick-add desktop popup with optional missed-task timer alerts."""

from __future__ import annotations

import sys
import threading
import tkinter as tk
from pathlib import Path
from tkinter import simpledialog, ttk

sys.path.insert(0, str(Path(__file__).resolve().parent))
import todo

TIMER_PRESETS = ["No timer", "10m", "15m", "30m", "1h", "2h", "Tomorrow 09:00"]


def save_access_code(code: str) -> None:
    """Write NOTIFY_ME_ACCESS_CODE into the local .env file."""
    todo.ENV_PATH.write_text(f"NOTIFY_ME_ACCESS_CODE={code.strip()}\n", encoding="utf-8")


class AlexaTodoPopup:
    """Compact floating window to add tasks with optional timers and notify Echo."""

    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Alexa Todo")
        self.root.geometry("450x440")
        self.root.resizable(False, False)
        self.root.configure(bg="#fafafa")

        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 450) // 2
        y = (self.root.winfo_screenheight() - 440) // 3
        self.root.geometry(f"450x440+{x}+{y}")

        self._build_ui()
        self.refresh_list()
        self.root.after(150, self.ensure_access_code)
        self.root.after(30_000, self._poll_due_tasks)

    def _build_ui(self) -> None:
        header = tk.Frame(self.root, bg="#fafafa", padx=16, pady=12)
        header.pack(fill="x")

        tk.Label(
            header,
            text="ALEXA TODO",
            font=("Consolas", 12, "bold"),
            fg="#18181b",
            bg="#fafafa",
        ).pack(side="left")

        tk.Label(
            header,
            text="Enter to add + chime",
            font=("Segoe UI", 9),
            fg="#71717a",
            bg="#fafafa",
        ).pack(side="right")

        entry_row = tk.Frame(self.root, bg="#fafafa", padx=16)
        entry_row.pack(fill="x")

        self.task_var = tk.StringVar()
        self.entry = tk.Entry(
            entry_row,
            textvariable=self.task_var,
            font=("Segoe UI", 11),
            relief="solid",
            bd=1,
            bg="#ffffff",
            fg="#18181b",
        )
        self.entry.pack(side="left", fill="x", expand=True, ipady=6)
        self.entry.bind("<Return>", lambda _e: self.on_add())
        self.entry.focus_set()

        self.add_btn = tk.Button(
            entry_row,
            text="Add",
            font=("Segoe UI", 10, "bold"),
            bg="#18181b",
            fg="#ffffff",
            activebackground="#27272a",
            activeforeground="#ffffff",
            relief="flat",
            padx=14,
            pady=5,
            cursor="hand2",
            command=self.on_add,
        )
        self.add_btn.pack(side="left", padx=(8, 0))

        timer_row = tk.Frame(self.root, bg="#fafafa", padx=16)
        timer_row.pack(fill="x", pady=(8, 0))

        tk.Label(
            timer_row,
            text="Missed-task timer:",
            font=("Segoe UI", 9),
            fg="#52525b",
            bg="#fafafa",
        ).pack(side="left")

        self.timer_var = tk.StringVar(value="No timer")
        self.timer_box = ttk.Combobox(
            timer_row,
            textvariable=self.timer_var,
            values=TIMER_PRESETS,
            width=16,
            font=("Segoe UI", 9),
        )
        self.timer_box.pack(side="left", padx=(8, 0))

        tk.Label(
            timer_row,
            text="(or type e.g. 45m, 21:30)",
            font=("Segoe UI", 8),
            fg="#71717a",
            bg="#fafafa",
        ).pack(side="left", padx=(8, 0))

        self.status_var = tk.StringVar(value="Ready.")
        tk.Label(
            self.root,
            textvariable=self.status_var,
            font=("Consolas", 9),
            fg="#52525b",
            bg="#fafafa",
            anchor="w",
            padx=16,
            pady=8,
        ).pack(fill="x")

        list_frame = tk.Frame(self.root, bg="#fafafa", padx=16)
        list_frame.pack(fill="both", expand=True)

        self.listbox = tk.Listbox(
            list_frame,
            font=("Segoe UI", 10),
            bg="#ffffff",
            fg="#18181b",
            selectbackground="#e4e4e7",
            selectforeground="#18181b",
            relief="solid",
            bd=1,
            activestyle="none",
        )
        self.listbox.pack(fill="both", expand=True)

        footer = tk.Frame(self.root, bg="#fafafa", padx=16, pady=12)
        footer.pack(fill="x")

        ttk.Button(footer, text="Mark Done", command=self.on_done).pack(side="left")
        ttk.Button(footer, text="Remove", command=self.on_remove).pack(side="left", padx=(8, 0))
        ttk.Button(footer, text="Set Key", command=self.on_set_key).pack(side="left", padx=(8, 0))
        ttk.Button(footer, text="Close (Esc)", command=self.root.destroy).pack(side="right")

        self.root.bind("<Escape>", lambda _e: self.root.destroy())

    def _prompt_and_save_key(self, title: str, prompt: str) -> bool:
        """Ask the user for their Notify Me access code and persist it to .env."""
        code = simpledialog.askstring(title, prompt, parent=self.root)
        if code and code.strip():
            save_access_code(code)
            return True
        return False

    def ensure_access_code(self) -> None:
        """Prompt once for the Notify Me access code if .env is not configured yet."""
        try:
            todo.load_access_code()
            return
        except RuntimeError:
            pass

        if self._prompt_and_save_key(
            "One-Time Setup",
            "Paste your Notify Me Access Code (from your email, starts with nmac.):",
        ):
            self.status_var.set("Access code saved to .env — ready!")
        else:
            self.status_var.set("Setup incomplete: click 'Set Key' to paste your Notify Me code.")

    def refresh_list(self) -> None:
        self.listbox.delete(0, tk.END)
        for idx, item in enumerate(todo.load_todos(), start=1):
            mark = "✓" if item.get("done") else "○"
            due_tag = todo.format_due_badge(item)
            self.listbox.insert(tk.END, f" {mark}  {idx}. {item['text']}{due_tag}")

    def _set_busy(self, busy: bool, msg: str) -> None:
        state = "disabled" if busy else "normal"
        self.add_btn.configure(state=state)
        self.entry.configure(state=state)
        self.status_var.set(msg)

    def on_add(self) -> None:
        text = self.task_var.get().strip()
        if not text:
            self.status_var.set("Enter a task first.")
            return
        timer_spec = self.timer_var.get().strip()
        try:
            todo.parse_due_spec(timer_spec)
        except SystemExit as err:
            self.status_var.set(str(err))
            return

        self.task_var.set("")
        self._set_busy(True, "Saving & pinging Echo...")

        def worker() -> None:
            try:
                todo.cmd_add(text, silent=False, due_spec=timer_spec)
                self.root.after(0, self._on_add_done, f"Added & Echo notified: {text}")
            except Exception as exc:  # noqa: BLE001
                self.root.after(0, self._on_add_done, f"Error: {exc}")

        threading.Thread(target=worker, daemon=True).start()

    def _on_add_done(self, status: str) -> None:
        self._set_busy(False, status)
        self.refresh_list()
        self.entry.focus_set()

    def _poll_due_tasks(self) -> None:
        """Check for overdue tasks every 30s while the popup stays open."""
        def worker() -> None:
            try:
                count = todo.cmd_check_due()
                if count:
                    self.root.after(0, self._on_due_reminded, count)
            except Exception:  # noqa: BLE001
                pass

        threading.Thread(target=worker, daemon=True).start()
        self.root.after(30_000, self._poll_due_tasks)

    def _on_due_reminded(self, count: int) -> None:
        self.refresh_list()
        self.status_var.set(f"Sent {count} missed-task reminder(s) to Echo!")

    def _selected_index(self) -> int | None:
        sel = self.listbox.curselection()
        return sel[0] + 1 if sel else None

    def on_done(self) -> None:
        idx = self._selected_index()
        if idx is None:
            self.status_var.set("Select a task to mark done.")
            return
        todo.cmd_done(idx, notify=False)
        self.refresh_list()
        self.status_var.set(f"Marked #{idx} done.")

    def on_remove(self) -> None:
        idx = self._selected_index()
        if idx is None:
            self.status_var.set("Select a task to remove.")
            return
        todo.cmd_remove(idx)
        self.refresh_list()
        self.status_var.set(f"Removed #{idx}.")

    def on_set_key(self) -> None:
        if self._prompt_and_save_key(
            "Notify Me Access Code",
            "Paste your Notify Me Access Code (starts with nmac.):",
        ):
            self.status_var.set("Access code updated in .env.")


def main() -> None:
    root = tk.Tk()
    AlexaTodoPopup(root)
    root.mainloop()


if __name__ == "__main__":
    main()
