<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# alexa-todo

**A minimal Python CLI that saves your tasks locally and chimes your Amazon Echo.**

`Python 3.10+` · `Zero Dependencies` · `Notify Me API`

</div>

---

Amazon deprecated the third-party Alexa Lists API in July 2024, so this tool pairs a local Markdown/JSON checklist with the **Notify Me** skill—giving you a yellow-ring alert on your Echo whenever you add a task from your terminal.

```powershell
python todo.py add "Ship weekend build"   # saves locally + pings Echo
python todo.py list                       # show tasks
python todo.py done 1                     # mark complete
python todo.py notify "Take a break"      # direct Echo alert
```

---

## Architecture

![Bento Overview](assets/workflow.png)

<details>
<summary>View step-by-step flowchart</summary>

<br/>

![Architecture Flowchart](assets/flowchart.png)

</details>

---

## Quick Setup

1. Enable **Notify Me** in the Amazon Alexa app and say *"Alexa, open Notify Me"* to get your access code.
2. Clone and add your key locally (`.env` and task files stay gitignored):

```powershell
git clone https://github.com/ismailshah-CS/alexa-todo.git
cd alexa-todo
copy .env.example .env
```

3. Paste `NOTIFY_ME_ACCESS_CODE=nmac.YOUR_CODE` into `.env` and run `python -m unittest -v test_todo.py`.
