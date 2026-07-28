# Revolut Social Engineering Simulation

A Social Engineering phishing simulation targeting the Revolut banking platform, developed as a university cybersecurity project. The portal replicates the Revolut login page and bypass authentication using QR code interception via Selenium.

## How It Works

1. The attacker runs `perform_attack.py` on their machine
2. Flask starts a fake Revolut login page at `http://localhost:5000`
3. The attacker shares the URL with the victim
4. When the victim opens the page, a Selenium browser opens automatically on the attacker's machine and connects to the real Revolut site
5. The real QR code is extracted from the Selenium browser and shown on the fake page
6. The victim aither scans the QR code and approves the login in his Revolut app or alternatively insert its phone number / email + personal Revolut PIN passcode, to then scan the QR code and approves the login in his Revolut app 
7. The Selenium browser on the attacker's machine is now inside the victim's account
8. The victim sees a fake error message and is redirected to the real Revolut site
9. Captured session cookies are saved to `app/captured_sessions.jsonl`
10. All submitted credentials (phone, email, passcode) are saved to `app/submissions.jsonl`

The process is **fully automated** — no human interaction is required on the attacker's side.

---

## Requirements and assumptions

- Python 3.8 or higher
- Google Chrome (installed on the attacker's machine)
- ChromeDriver matching your Chrome version (handled automatically by Selenium)
- Internet connection

---

## Project Structure

```
Revolut_phishing/
├── perform_attack.py       ← Single entry point — run this to start everything
├── README.md               ← This file
└── app/
    ├── app.py              ← Flask + Selenium backend
    ├── main.js             ← Frontend logic
    ├── index.html          ← Fake Revolut login page
    ├── requirements.txt    ← Python dependencies
    └── css/
        ├── fonts.css
        ├── reset.css
        ├── main.css
        └── mfa.css
```

---

## Running the Simulation

### Step 1 — Open a terminal in the project folder

Navigate to the `Revolut_phishing/` folder where `perform_attack.py` is located.

### Step 2 — Run the script

**Auto-detect OS:**
```bash
python perform_attack.py
```

**Manual OS override:**
```bash
python perform_attack.py --os windows
python perform_attack.py --os mac
python perform_attack.py --os linux
```

Use ```py``` or ```python``` or ```python3``` depending on what you have installed.

### Step 3 — Wait for setup to complete

The script will:
- Create a virtual environment (`venv/`) in the project folder
- Install all required packages automatically
- Open a new terminal window running the Flask server
- Print a confirmation when the server is ready

You do **not** need to install anything manually beforehand.

### Step 4 — Opening the fake login webpage on the victim's side (experimental, not deployed in a real world scenario)

There are two ways to simulate this attack:

---

**Option A — Same machine (attacker and victim on the same computer):**

Attacker side: Refer to steps 1, 2 and 3 reported above. <br>

Victim side: Open the fake page directly at
```
http://localhost:5000
```

---

**Option B — Same local network (attacker and victim on different devices, same WiFi or router):**

First, find the attacker machine's local IP address:

- **Windows:** open a terminal and run `ipconfig`, look for `IPv4 Address` under your active network adapter
- **Mac:** open a terminal and run `ifconfig | grep "inet "`, look for the address starting with `192.168.` or `10.`
- **Linux:** open a terminal and run `ip a | grep "inet "`, look for the address

Attacker side: Refer to steps 1, 2 and 3 reported above. <br>

Victim side: Open the fake page at:
```
http://<attacker-ip>:5000
```
For example: `http://192.168.1.45:5000`

**Important — firewall configuration for option B:**

The attacker's machine must allow inbound connections on port 5000. If the victim cannot reach the page, disable the firewall temporarily or add a rule for port 5000:

- **Windows:** open *Windows Defender Firewall → Advanced Settings → Inbound Rules → New Rule*, select Port, enter `5000`, allow the connection
- **Mac:** go to *System Settings → Network → Firewall*, either turn it off temporarily or add an exception for port 5000
- **Linux (ufw):** run `sudo ufw allow 5000` — to remove it afterwards run `sudo ufw deny 5000`

### Step 5 — Wait for results

Once the victim scans the QR code and approves the login:
- The terminal window shows **SESSION CAPTURED**
- Session cookies are saved to `app/captured_sessions.jsonl`
- Submitted credentials are saved to `app/submissions.jsonl`

### Step 6 — Stop the simulation

The attacker can stop the simulation by pressing `Ctrl+C` in the terminal running `perform_attack.py`.

---

## Output Files

Both files are created automatically inside the `app/` folder when the simulation runs.

| File | Contents |
|------|----------|
| `app/submissions.jsonl` | Phone numbers, email addresses, and passcodes submitted by the victim |
| `app/captured_sessions.jsonl` | Session cookies captured after victim login |

Each line is a JSON object.<br>

Example entry in `captured_sessions.jsonl`:
```json
{
  "timestamp": "2026-05-30T12:34:56+00:00",
  "identifier": "qr_login",
  "cookies": { "id": "eyJ...", "revo_device_id": "..." },
  "location": "https://app.revolut.com/home",
  "status_code": 200
}
```

Examples entry in `submissions.jsonl`:
```json
{
  "timestamp": "2026-05-30T12:34:56+00:00",
  "type": "phone",
  "prefix": "+39",
  "value": "123 456 7890"
}

{
  "timestamp": "2026-05-30T12:35:10+00:00",
  "type": "passcode",
  "prefix": "",
  "value": "123456"
}
```

The `type` field can be `phone`, `email`, or `passcode`. Each input is saved as a separate line.

---

## Results

This Social Egineering attack simulation allows the attacker to obtain:<br>

If the victim directly scans the QR code on the right side of the fake login webpage and approves the request:
1. An authenticated session inside the victim's Revolut account, from which any banking operation can be performed

If the victim follows the steps on the lef side of the fake login webpage:
1. The victim's phone number or email address (in plain text)
2. The victim's personal Revolut PIN passcode (in plain text)
3. An authenticated session inside the victim's Revolut account, from which any banking operation can be performed

---

## Troubleshooting

**Chrome version mismatch:**
If Selenium fails to open Chrome, make sure your Chrome browser is up to date. ChromeDriver is managed automatically by Selenium.

**Port 5000 already in use:**
Another application is using port 5000. Stop it before running the simulation, or change `FLASK_PORT` in `perform_attack.py` and `app.py`.

**No terminal window opens on Linux:**
If no supported terminal emulator is found (`gnome-terminal`, `xterm`, `konsole`, `xfce4-terminal`), the server runs in the background and logs are written to `server.log` in the project folder.

**Virtual environment already exists:**
The script skips creation and reuses the existing `venv/`. To force a fresh install, delete the `venv/` folder and run again.