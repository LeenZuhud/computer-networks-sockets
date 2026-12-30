# Socket Networking Suite (ENCS3320)

A computer networks project built using Python's low-level `socket` programming. Developed for the **Computer Networks (ENCS3320)** course at **Birzeit University**, this project bridges theoretical networking concepts with practical transport-layer and application-layer implementations.

---

## 📋 Overview

The project is divided into three main parts:

1. **Part 1 – Network Diagnostic Tools & Packet Analysis:** Real-world network measurements using `ping`, `tracert`, `nslookup`, and `telnet`, alongside packet-level DNS traffic analysis using **Wireshark**.
2. **Part 2 – Hybrid TCP/UDP Client–Server Application:** A mixed-protocol system (`server2.py` & `client.py`) demonstrating reliability vs. speed by combining TCP control signaling with high-volume UDP data streaming.
3. **Part 3 – Raw Socket HTTP Web Server:** A complete, multi-feature web server (`server.py`) built from scratch without web frameworks, supporting multilingual pages, static file serving, HTTP 307 redirects, custom 404 error pages, SHA-256 password hashing, and cookie-based session authentication.

---

## 🛠️ Project Structure

```text
├── server2.py          # Part 2: Hybrid TCP/UDP server (Port 8090)
├── client.py           # Part 2: Hybrid TCP/UDP client
├── server.py           # Part 3: Raw-socket HTTP web server (Port 8099)
├── main_en.html        # English main landing page
├── main_ar.html        # Arabic (RTL) main landing page
├── login.html          # User login page
├── register.html       # User registration page
├── protected.html      # Session-protected dashboard page
├── style.css           # External stylesheet
├── data.txt            # User credentials storage (username:sha256_hash)
├── birzeit_logo.png    # Static image asset
├── logo.png            # Static image asset
└── network_pic.jpg     # Static image asset
```

---

## 🚀 How to Run

### Prerequisites
* **Python 3.x** (Uses only standard libraries: `socket`, `hashlib`, `uuid`, `time`)

### Running Part 2: TCP & UDP Client–Server (Port `8090`)
1. Open a terminal and start the server:
   ```bash
   python server2.py
   ```
2. Open a second terminal and run the client:
   ```bash
   python client.py
   ```
* **How it works:** The client sends `START` over TCP, streams integers from `0` to `1,000,000` in separate UDP datagrams, and sends `END` over TCP. The server tracks and prints the total packets received and any out-of-order packets.

### Running Part 3: Custom HTTP Web Server (Port `8099`)
1. Start the web server:
   ```bash
   python server.py
   ```
2. Open your browser and visit:
   ```text
   http://localhost:8099
   ```

---

## 🌐 Web Server Routes & Features

| Route / Path | Description |
| :--- | :--- |
| `/`, `/index.html`, `/main_en.html`, `/en` | Serves the English homepage (`200 OK`) |
| `/ar` | Serves the Arabic right-to-left (RTL) homepage (`200 OK`) |
| `/register.html` & `POST /register` | Registers new users and stores **SHA-256** hashed passwords in `data.txt` |
| `/login.html` & `POST /login` | Authenticates users and issues an `HttpOnly` `session_id` cookie |
| `/protected.html` | Validates session cookies in memory (`401 Unauthorized` if not logged in) |
| `/logout` | Deletes the active session and clears the browser cookie (`Max-Age=0`) |
| `/rt`, `/chat`, `/cf` | Issues `307 Temporary Redirect` to Ritaj, ChatGPT, and Cloudflare |
| `/*` (Non-existent paths) | Serves a custom `404 Not Found` HTML page displaying client IP and port |

---

## 👥 Team Members

* **Basamt Yasin** – `1231850`
* **Celine Nasser Elddin** – `1230867`
* **Leen Zuhud** – `1232451`

**Course:** Computer Networks (`ENCS3320`) – First Semester 2025/2026  
**Instructors:** Dr. Mohammad Jubran & Dr. Ibraheem Nimer
