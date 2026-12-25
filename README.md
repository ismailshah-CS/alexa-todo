<div align="center">

<img src="assets/pixel-flow.gif" alt="Alexa Todo Pixel Workflow" width="680" />

# Alexa Todo

**A clean Windows PC app that keeps your to-do list, sets timers, and alerts Amazon Alexa or Home Assistant.**

</div>

---

## Get Started in 2 Steps

### 1. Download & Open the App
1. Download **`AlexaTodo-Windows.zip`** from the [**Latest Release**](https://github.com/ismailshah-CS/alexa-todo/releases/latest).
2. Right-click the ZIP -> **Extract All** -> open the folder and double-click **`Alexa Todo`** (`Alexa Todo.vbs`).
   * *No Python setup or coding needed — it opens directly and pins an **`Alexa Todo`** icon to your Desktop.*

### 2. Paste Your Code
Open the **Providers** tab inside the app, turn **Enabled** ON for the one you want, paste your code, and click **Save** -> **Test**:

* **Amazon Alexa (Chime & Yellow Ring — Notify Me):**
  In your Alexa phone app enable **Notify Me** -> say *"Alexa, open Notify Me"* -> copy the `nmac....` code from your email and paste it here.
* **Amazon Alexa (Spoken Out Loud — Voice Monkey):**
  Enable **Voice Monkey** in your Alexa app, create a webhook at [voicemonkey.io](https://voicemonkey.io/), and paste that link here.
* **Home Assistant:**
  In Home Assistant go to **Profile -> Security -> Long-Lived Access Tokens -> Create Token**, and paste your URL + token here.

---

## How to Use

* **Add a task:** Type your task and press **Enter** — your Echo chimes right away.
* **Set a timer:** Pick **10 min**, **30 min**, **1 hr**, **Tomorrow 9 AM**, or choose any **Date & Time** from the calendar box. If you don't finish it in time, Alexa reminds you automatically.
* **Hear your tasks on Echo:** Say **"Alexa, what did I miss?"**
* **Finish or delete:** Click the checkbox when done, or click **Remove**.

---

<details>
<summary>Architecture &amp; Developer Notes</summary>

<br/>

![Bento Overview](assets/workflow.png)

<br/>

![Architecture Flowchart](assets/flowchart.png)

</details>
