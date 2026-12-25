<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# alexa-todo

**A Windows Fluent desktop app & CLI that syncs local tasks and alerts Amazon Alexa or Home Assistant.**

`Windows PC App (.exe)` · `Python 3.10+` · `Alexa (Notify Me & Voice Monkey)` · `Home Assistant`

</div>

---

Amazon deprecated the third-party Alexa Lists API in July 2024. **alexa-todo** bridges that gap with a clean Windows 11 Fluent desktop app, date/time missed-task reminders, and plug-and-play support for **Amazon Alexa** (**Notify Me** & **Voice Monkey**) and **Home Assistant**.

## Download & Setup

### Option A: Windows PC App (Recommended — No Python Needed)
1. Download **`AlexaTodo.exe`** from the [**Latest Release**](https://github.com/ismailshah-CS/alexa-todo/releases/latest).
2. Double-click **`AlexaTodo.exe`** and open the **Providers** tab to connect Alexa or Home Assistant.

### Option B: Run from Source (Python 3.10+)
1. Clone the repo (or **Code → Download ZIP** and extract) and run **`Setup.bat`** to add the **`Alexa Todo`** Desktop shortcut and global `todo` command.
2. Open **`Alexa Todo`** → **Providers** → enter your credentials, toggle **Enabled**, and click **Test**:
   * **Alexa · Notify Me:** Enable the *Notify Me* skill in the Alexa app, say *"Alexa, open Notify Me"*, and paste your access code (`nmac....`).
   * **Alexa · Voice Monkey:** Paste your Voice Monkey Inbound Webhook URL for spoken TTS announcements.
   * **Home Assistant:** Enter your Home Assistant URL (e.g. `http://homeassistant.local:8123`), Long-Lived Access Token, and service (e.g. `persistent_notification/create` or `notify/alexa_media`).

---

## Usage

* **Desktop App:** Type a task, pick a quick **Reminder timer** (`10 min`, `30 min`, `1 hr`, `Tomorrow 9:00 AM`) or choose an exact **Date & Time** from the picker, and press **Enter**. Unfinished tasks trigger an automatic reminder via Windows Task Scheduler (`AlexaTodoReminder`).
* **CLI (`todo`):** Run `todo add "Your task" --in 30m`, `todo list`, `todo done 1`, or `todo ui` from CMD or PowerShell anywhere.
* **Echo Alert:** When your Echo chimes and glows yellow, say **"Alexa, what did I miss?"**

---

## Architecture

![Bento Overview](assets/workflow.png)

<details>
<summary>View step-by-step flowchart &amp; CLI commands</summary>

<br/>

![Architecture Flowchart](assets/flowchart.png)

```powershell
todo ui                           # open Fluent desktop app
todo add "Ship build" --in 30m    # save locally + notify enabled providers
todo list                         # show tasks
todo done 1                       # mark complete
todo remove 1                     # delete task
todo check-due                    # notify overdue timers
python -m unittest -v test_todo.py
```

</details>
