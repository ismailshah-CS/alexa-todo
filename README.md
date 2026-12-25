<div align="center">

<img src="assets/pixel-flow.gif" alt="EchoNote" width="640" />

# EchoNote

**Type a task on your Windows PC and get notified on your Amazon Alexa.**

</div>

---

## Get Started in 2 Easy Steps

### Step 1: Download & Open
1. Click here to download directly: [**Download EchoNote for Windows**](https://github.com/ismailshah-CS/echonote/releases/latest/download/EchoNote-Windows.zip).
2. Open your **Downloads** folder, right-click **`EchoNote-Windows.zip`**, and click **Extract All...** -> **Extract**.
3. Open the extracted **`EchoNote`** folder *(if you see an `EchoNote-Windows` folder first, open it and then open **`EchoNote`** inside)*, then double-click **`EchoNote`** *(shown as `EchoNote.vbs` if file extensions are turned on)*.
   * *If Windows asks "Do you want to open this file?", click **Open** (or **More info -> Run anyway**).*
   * *No installer or extra software needed. On first run, it automatically puts an **`EchoNote`** icon on your Desktop and sets up 1-minute background timer checks.*

### Step 2: Connect Your Alexa (One-Time Setup)
1. Open the **Amazon Alexa** app on your phone -> tap **More** -> **Skills & Games**.
2. Search for **Notify Me** *(by **Thomptronics**)*, tap **Enable to Use**, sign in with your Amazon account, and **allow notifications**.
3. Say **"Alexa, open Notify Me"** out loud to your Echo speaker.
4. Check the **email linked to your Amazon account** *(check Spam/Promotions if you don't see it)* and copy the code starting with `nmac.`.
5. In **EchoNote**, open **Providers** -> **Amazon Alexa · Notify Me**:
   * Paste the code into **Access Code**.
   * Turn **Enabled** **ON**.
   * Click **Save**, then click **Test Echo** — your Alexa will chime right away.

---

## How to Use EchoNote

* **Add a task:** Open **Tasks**, type what you need to do, and press **Enter** (or click **Add Task**). Your Alexa chimes right away.
* **Set a reminder timer:** Pick a **Reminder timer** (`In 10 minutes`, `In 30 minutes`, `In 1 hour`, `In 2 hours`, `Tomorrow 9:00 AM`, or **Pick date & time**) before adding the task. If it isn't checked off before time runs out, Alexa reminds you automatically *(keep your PC powered on for scheduled timers to send)*.
* **Hear your tasks on Alexa:** When your Echo chimes or glows yellow, say **"Alexa, what are my notifications?"**
* **Finish or remove a task:** Tick the checkbox next to a task when done, or click **Remove**. Use **All / Active / With Timer / Completed** to filter your list.
* **Change the app theme:** Open **Settings** on the left and choose **System**, **Windows 11 (Default)**, **Light (Pastel Grid)**, or **Dark (PixelNote)** under **Choose your mode**.

---

## Important Links

| What you need | Link |
| :--- | :--- |
| **Download EchoNote (Windows)** | [EchoNote-Windows.zip (Latest)](https://github.com/ismailshah-CS/echonote/releases/latest/download/EchoNote-Windows.zip) |
| **All Versions & Updates** | [GitHub Releases](https://github.com/ismailshah-CS/echonote/releases) |
| **Need Help / Report an Issue** | [GitHub Issues](https://github.com/ismailshah-CS/echonote/issues) |
| **Alexa Notify Me Guide** | [notifymyecho.com](https://www.notifymyecho.com/) |
| **Alexa Spoken Voice (Optional)** | [voicemonkey.io](https://voicemonkey.io/) · [Dashboard](https://app.voicemonkey.io/) |
| **Home Assistant (Optional)** | [home-assistant.io](https://www.home-assistant.io/) |

---

<details>
<summary>Optional: Voice Monkey (Spoken Announcements), Home Assistant &amp; Developer Setup</summary>

<br/>

### Alexa Spoken Announcements (Voice Monkey)
Want Alexa to speak tasks out loud automatically without asking?
1. Enable the **Alexa Voice Monkey** skill in your Alexa phone app (using the same Amazon store region as your Echo, e.g. `amazon.in` or `amazon.com`).
2. At [voicemonkey.io](https://voicemonkey.io/), create a **Speaker** and set up the Alexa Routine in your Alexa app:
   * **More -> Routines -> +**
   * **When this happens:** `Smart Home -> Alexa Voice Monkey v3 -> VM Speakers -> <Your Speaker>`
   * **Add action:** `Skills -> Voice Monkey` *(do not use a typed Custom command)*
   * **From:** Select your physical Echo speaker and **Save**.
3. In Voice Monkey, create an **Inbound Webhook** with an **Announcement** action for your speaker and set Speech Text to `{WEBHOOK.<your-webhook-name>.message}`.
4. Copy the webhook URL (`https://api-v3.voicemonkey.io/catch/...`), paste it into **EchoNote -> Providers -> Amazon Alexa · Voice Monkey**, turn **Enabled** **ON**, click **Save**, and click **Test TTS**.

### Home Assistant
1. In Home Assistant, go to **Profile -> Security -> Long-Lived Access Tokens -> Create Token**.
2. Open **EchoNote -> Providers -> Home Assistant** and fill in:
   * **Home Assistant URL** (e.g. `http://homeassistant.local:8123`)
   * **Service** (default `persistent_notification/create`, or a `notify/...` / `tts/...` service)
   * **Long-Lived Access Token**
   * **Target Entity ID** *(optional, e.g. `media_player.echo_dot`)*
3. Turn **Enabled** **ON**, click **Save**, and click **Test Home Assistant**.

### Run From Source (Developers)
* Requires **Python 3.10+** on Windows.
* Clone the repository and double-click `Setup.bat` (creates the Desktop shortcut, background reminder task `EchoNoteReminder`, and global `todo` terminal command), or run `python app.py`.
* Run tests with:
  ```powershell
  python -m unittest -v test_todo.py
  ```
* Build the portable Windows zip with:
  ```powershell
  .\build-portable.ps1
  ```

<br/>

![Bento Overview](assets/workflow.png)

<br/>

![Architecture Flowchart](assets/flowchart.png)

</details>
