<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# alexa-todo

**A minimal Python CLI & quick-add popup that saves tasks locally and chimes your Amazon Echo.**

`Python 3.10+` · `Zero Dependencies` · `Notify Me API`

</div>

---

Amazon deprecated the third-party Alexa Lists API in July 2024, so this tool pairs a local checklist with the **Notify Me** skill—giving you a yellow-ring alert on your Echo whenever you add a task from your laptop.

## 3-Step Setup (No Coding Needed)

1. **Get your Alexa code:** Open the **Amazon Alexa** app → enable the **Notify Me** skill → say *"Alexa, open Notify Me"* and copy the code from your email.
2. **Download & double-click `Setup.bat`:** Click **Code → Download ZIP** above, extract the folder, and double-click **`Setup.bat`** *(requires Python 3.10+)*.
3. **Paste your code once:** When the **`Alexa Todo`** popup opens, paste your code and you're done.

---

## How to Use

* **Desktop Popup (Easiest):** Double-click **`Alexa Todo`** on your Desktop -> type a task -> optionally pick a **Timer** (`10m`, `30m`, `1h`, `Tomorrow 09:00`) -> press **Enter**. If you don't mark it done before the timer expires, Alexa notifies you automatically!
* **Terminal (`todo`):** Open CMD or PowerShell anywhere and run `todo add "Your task" --in 30m`, `todo list`, or `todo done 1`.
* **Hear it on Echo:** When your Echo chimes and glows yellow, say **"Alexa, what did I miss?"**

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
