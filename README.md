<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# Alexa Todo

**A clean Windows PC app that keeps your to-do list, sets missed-task timers, and sends alerts to Amazon Alexa or Home Assistant.**

</div>

---

## Step 1: Download & Install on Your Windows PC

1. **Install Python (one-time):** Download Python from [python.org/downloads](https://www.python.org/downloads/). During installation, make sure to check **"Add python.exe to PATH"**.
2. **Download this app:** Scroll to the top of this page, click the green **`<> Code`** button, and click **Download ZIP**.
3. **Extract & Run Setup:** Right-click the downloaded ZIP file -> **Extract All** -> open the extracted folder and double-click **`Setup.bat`**.
   * This adds an **`Alexa Todo`** icon to your Desktop, turns on background missed-task reminders, and opens the app.

---

## Step 2: Connect Your Alexa (or Home Assistant)

Open **`Alexa Todo`** from your Desktop, click **Providers** on the left menu, and connect any option below:

### Option A: Amazon Alexa — Chime & Yellow Ring (Notify Me)
1. Open the **Amazon Alexa** app on your phone -> **More** -> **Skills & Games**.
2. Search for **Notify Me** -> tap **Enable to Use** and link your Amazon account.
3. Say **"Alexa, open Notify Me"** out loud to your Echo device.
4. Check your email from Notify Me and copy the access code (starts with `nmac.`).
5. In the **Alexa Todo** app -> **Providers** -> paste the code into **Notify Me**, switch **Enabled** ON, and click **Save** -> **Test Echo**.

### Option B: Amazon Alexa — Spoken Announcement (Voice Monkey)
1. Enable the **Voice Monkey** skill in your Alexa app, sign in at [voicemonkey.io](https://voicemonkey.io/), and create an **Inbound Webhook** for your Echo.
2. Paste that webhook link into **Voice Monkey** in the **Providers** tab, switch **Enabled** ON, and click **Save** -> **Test TTS**.

### Option C: Home Assistant (Optional)
1. In Home Assistant, click your profile icon (bottom-left) -> **Security** -> **Long-Lived Access Tokens** -> **Create Token**.
2. Enter your Home Assistant address (for example `http://homeassistant.local:8123`) and token under **Home Assistant** in **Providers**, switch **Enabled** ON, and click **Save** -> **Test Home Assistant**.

---

## Step 3: How to Use the App

* **Add a task:** Open **`Alexa Todo`** from your Desktop, type your task in the box, and press **Enter**. Your Echo will immediately chime and glow yellow.
* **Add a missed-task timer:** Before pressing Enter, pick a quick timer (**10 minutes**, **30 minutes**, **1 hour**, **Tomorrow 9:00 AM**) or click the **Date & Time** calendar box to pick an exact day and time. If you don't check off the task before that time, Alexa sends you a missed-task reminder automatically (even if you closed the app window).
* **Listen on Alexa:** Whenever your Echo chimes or lights up yellow, say **"Alexa, what did I miss?"**
* **Finish or delete tasks:** Click the checkbox next to a task when you finish it, use the filter tabs (**All**, **Active**, **With Timer**, **Completed**), or click **Remove**.

---

<details>
<summary>For Developers: Architecture &amp; Terminal Commands</summary>

<br/>

![Bento Overview](assets/workflow.png)

<br/>

![Architecture Flowchart](assets/flowchart.png)

```powershell
todo ui                           # open desktop app
todo add "Ship build" --in 30m    # add task with timer
todo list                         # list tasks
todo done 1                       # mark task #1 done
todo remove 1                     # remove task #1
todo check-due                    # notify overdue timers
python -m unittest -v test_todo.py
```

</details>
