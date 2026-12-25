<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# alexa-todo

**A Windows Fluent desktop app & CLI that syncs local tasks and alerts Amazon Alexa or Home Assistant.**

`Python 3.10+` · `Zero Dependencies` · `Alexa (Notify Me & Voice Monkey)` · `Home Assistant`

</div>

---

Amazon deprecated the third-party Alexa Lists API in July 2024. **alexa-todo** bridges that gap with a clean Windows 11 Fluent desktop app, background missed-task timers, and plug-and-play support for **Amazon Alexa** (**Notify Me** & **Voice Monkey**) and **Home Assistant**.

## Setup

1. **Download & run `Setup.bat`:** Clone the repo (or **Code → Download ZIP** and extract) and run **`Setup.bat`** *(requires Python 3.10+ on Windows)*.
2. **Connect your provider(s):** Open **`Alexa Todo`** from your Desktop → click **Providers** → paste your credentials, toggle **Enabled**, and click **Test**:
   * **Alexa · Notify Me:** Enable the *Notify Me* skill in the Alexa app, say *"Alexa, open Notify Me"*, and paste your access code (`nmac....`).
   * **Alexa · Voice Monkey:** Paste your Voice Monkey Inbound Webhook URL for instant spoken TTS announcements.
   * **Home Assistant:** Enter your Home Assistant URL (e.g. `http://homeassistant.local:8123`), Long-Lived Access Token, and service (e.g. `persistent_notification/create` or `notify/alexa_media`).

---

## Usage

* **Desktop App:** Open **`Alexa Todo`** from your Desktop, type a task, optionally pick a **Timer** (`10m`, `30m`, `1h`, `Tomorrow 09:00`), and press **Enter**. Overdue uncompleted tasks trigger an automatic reminder via Windows Task Scheduler (`AlexaTodoReminder`).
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
