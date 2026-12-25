<div align="center">

<img src="assets/pixel-flow.gif" alt="EchoNote" width="640" />

# EchoNote

**Write a task on your Windows PC and get a reminder chime on your Amazon Alexa.**

</div>

---

## How to Get Started (2 Steps)

### Step 1: Download & Open
1. Click here to download: [**Download EchoNote for Windows**](https://github.com/ismailshah-CS/echonote/releases/latest) *(click **`EchoNote-Windows.zip`**)*.
2. Right-click the downloaded file -> **Extract All**.
3. Open the folder and double-click **`EchoNote`**.
   * *That’s it — no installation needed. It also adds an **`EchoNote`** icon to your Desktop.*

### Step 2: Connect Your Alexa (One-Time)
1. Open the **Amazon Alexa** app on your phone -> tap **More** -> **Skills & Games**.
2. Search for **Notify Me**, tap **Enable to Use**, and sign in with your Amazon account.
3. Say **"Alexa, open Notify Me"** out loud to your Echo speaker.
4. Open your email, copy the code it sent you (starts with `nmac.`), paste it inside **EchoNote -> Providers -> Notify Me**, switch **Enabled** ON, and click **Save**.

---

## How to Use EchoNote

* **Add a task:** Type what you need to do and press **Enter**. Your Alexa will chime right away.
* **Set a reminder timer:** Before pressing Enter, pick a timer (like **10 minutes**, **30 minutes**, **1 hour**) or choose an exact **Date & Time**. If you don't finish it in time, Alexa reminds you automatically.
* **Hear your tasks:** When your Alexa chimes or glows yellow, say **"Alexa, what did I miss?"**
* **Finish or delete:** Click the box next to a task when you’re done, or click **Remove**.

---

<details>
<summary>Optional: Voice Monkey, Home Assistant &amp; Developer Info</summary>

<br/>

* **Alexa Spoken Announcements (Voice Monkey):** Enable **Voice Monkey** in your Alexa app, create a link at [voicemonkey.io](https://voicemonkey.io/), and paste it into **EchoNote -> Providers -> Voice Monkey**.
* **Home Assistant:** Go to **Home Assistant -> Profile -> Security -> Long-Lived Access Tokens -> Create Token**, and paste your address and token into **EchoNote -> Providers -> Home Assistant**.

<br/>

![Bento Overview](assets/workflow.png)

<br/>

![Architecture Flowchart](assets/flowchart.png)

</details>
