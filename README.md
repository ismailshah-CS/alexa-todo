<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# alexa-todo

**A minimal Python CLI & quick-add popup that saves tasks locally and chimes your Amazon Echo.**

`Python 3.10+` · `Zero Dependencies` · `Notify Me API`

</div>

---

Amazon deprecated the third-party Alexa Lists API in July 2024, so this tool pairs a local checklist with the **Notify Me** skill—giving you a yellow-ring alert on your Echo whenever you add a task from your laptop.

## Setup

1. **Enable Notify Me:** In the **Amazon Alexa** app, enable the **Notify Me** skill, then say *"Alexa, open Notify Me"* to receive your access code by email.
2. **Download & run `Setup.bat`:** Clone the repo (or **Code → Download ZIP** and extract) and run **`Setup.bat`** *(requires Python 3.10+ on Windows)*.
3. **Enter your key:** Paste your access code into the **`Alexa Todo`** popup on first launch—it saves automatically to `.env` (gitignored).

---

## Usage

* **Desktop Popup:** Open **`Alexa Todo`** from your Desktop, enter a task, optionally pick a **Timer** (`10m`, `30m`, `1h`, `Tomorrow 09:00`), and press **Enter**. Unfinished tasks trigger an automatic Echo alert when their timer expires.
* **CLI (`todo`):** Run `todo add "Your task" --in 30m`, `todo list`, or `todo done 1` from CMD or PowerShell anywhere.
* **Echo Alert:** When your Echo chimes and glows yellow, say **"Alexa, what did I miss?"**

---

## Architecture

![Bento Overview](assets/workflow.png)

<details>
<summary>View step-by-step flowchart &amp; CLI commands</summary>

<br/>

![Architecture Flowchart](assets/flowchart.png)

```powershell
todo add "Ship weekend build"   # save locally + chime Echo
todo ui                           # open desktop popup
todo list                         # show tasks
todo done 1                       # mark complete
todo remove 1                     # delete task
python -m unittest -v test_todo.py
```

</details>
