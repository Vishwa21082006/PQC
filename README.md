# 🛡️ PQC Browser Demo — Post-Quantum Cryptography Secure Search Engine

A real-time Post-Quantum Cryptography (PQC) browser prototype built with **Python**, **Streamlit**, and **liboqs**. It demonstrates a quantum-safe encrypted search engine using NIST-standardized algorithms **ML-KEM-768** (key exchange) and **ML-DSA-44** (digital signatures).

---

## 📌 Features

- 🔐 **Quantum-Safe Key Exchange** — ML-KEM-768 (CRYSTALS-Kyber) for key encapsulation
- ✍️ **Digital Signatures** — ML-DSA-44 (CRYSTALS-Dilithium) for server identity verification
- 🔍 **Encrypted Web Search** — Queries and results encrypted over the wire using shared secrets
- 🖼️ **Secure Image Search** — Fetches and displays images through the PQC tunnel
- 📖 **Wikipedia Definitions** — Instant knowledge graph answers
- 🌐 **Multi-Language Translation** — Translate results to Tamil & Hindi
- 🛡️ **URL Safety Checker** — Flags potentially unsafe links

---

## 🏗️ Architecture

```
┌─────────────────────┐         PQC Tunnel          ┌─────────────────────┐
│   Streamlit Client   │ ◄──── ML-KEM-768 ────────► │    Python Server     │
│   (dashboard_v9.py)  │ ◄──── ML-DSA-44  ────────► │    (server_v6.py)    │
│                       │                             │                      │
│  • Search UI          │   Encrypted Query/Response  │  • DuckDuckGo Search │
│  • Key Generation     │ ◄─── XOR with Shared Key ──►│  • Wikipedia API     │
│  • Signature Verify   │                             │  • Image Fetch       │
│  • Translation        │                             │  • URL Safety Check  │
└─────────────────────┘                               └─────────────────────┘
        Browser (localhost:8501)                         Server (localhost:65432)
```

---

## 📋 Prerequisites

- **Python 3.11+**
- **liboqs** (Open Quantum Safe C library) — must be installed on your system
- **pip** (Python package manager)

### Install liboqs (C Library)

> `liboqs` is the underlying C library required by `liboqs-python`. Follow the [official install guide](https://github.com/open-quantum-safe/liboqs#quickstart) or use:

**Windows (vcpkg):**
```bash
vcpkg install liboqs
```

**Ubuntu/Debian:**
```bash
sudo apt install cmake gcc ninja-build
git clone https://github.com/open-quantum-safe/liboqs.git
cd liboqs && mkdir build && cd build
cmake -GNinja .. && ninja && sudo ninja install
```

**macOS (Homebrew):**
```bash
brew install liboqs
```

---

## 🚀 Setup & Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd pqc-browser-demo
```

### 2. Create a Virtual Environment

```bash
python -m venv venv
```

### 3. Activate the Virtual Environment

**Windows (PowerShell):**
```powershell
.\venv\Scripts\Activate.ps1
```

**Windows (CMD):**
```cmd
venv\Scripts\activate.bat
```

**Linux / macOS:**
```bash
source venv/bin/activate
```

### 4. Install Dependencies

```bash
pip install streamlit liboqs-python ddgs deep-translator wikipedia
```

Or install all packages at once:

```bash
pip install streamlit liboqs-python ddgs deep-translator wikipedia beautifulsoup4 requests lxml pillow
```

---

## ▶️ Running the Project

You need **two terminals** — one for the server and one for the dashboard.

### Terminal 1 — Start the Server

```bash
python server_v6.py
```

You should see:
```
1. Loading Libraries...
--- 🖼️ LEVEL 7 PQC SERVER (Multimedia) ---
[SERVER] Listening on 127.0.0.1:65432...
```

### Terminal 2 — Start the Dashboard

```bash
streamlit run dashboard_v9.py
```

You should see:
```
You can now view your Streamlit app in your browser.
Local URL: http://localhost:8501
```

### Open in Browser

Navigate to **http://localhost:8501** in your web browser.

---

## 🎮 How to Use

1. Open the dashboard at `http://localhost:8501`
2. Type a search query (e.g., *"Artificial Intelligence"*, *"Black Hole"*, *"Quantum Computing"*)
3. Click **Smart Search 🚀**
4. The app will:
   - Establish a quantum-safe encrypted tunnel with the server
   - Verify the server's identity using ML-DSA-44 digital signatures
   - Send your query encrypted using the shared secret
   - Display decrypted results: web links, Wikipedia definitions, and images
5. Use the **Translate** dropdown to switch results to Tamil or Hindi

---

## 📁 Project Structure

| File | Description |
|---|---|
| `server_v6.py` | **Main server** — handles PQC handshake, search, images, and encryption |
| `dashboard_v9.py` | **Main dashboard** — Streamlit UI with search, translation, and display |
| `server.py` | Basic server (v1) — simple KEM handshake only |
| `dashboard.py` | Basic dashboard (v1) — simple handshake UI |
| `server_v3.py` – `server_v5.py` | Intermediate server versions with incremental features |
| `dashboard_v3.py` – `dashboard_v8.py` | Intermediate dashboard versions |
| `client.py` | Standalone CLI client for testing |
| `translator.py` | Translation utility module |
| `check_algos.py` | Script to list available PQC algorithms from liboqs |
| `liboqs-python/` | Local copy of the liboqs Python bindings |

---

## 🔧 Configuration

Both server and dashboard use these defaults (defined at the top of each file):

| Setting | Value |
|---|---|
| Host | `127.0.0.1` |
| Port | `65432` |
| KEM Algorithm | `ML-KEM-768` (NIST Level 3) |
| Signature Algorithm | `ML-DSA-44` |

---

## 🧪 PQC Algorithms Used

| Algorithm | Type | NIST Level | Purpose |
|---|---|---|---|
| **ML-KEM-768** (Kyber) | Key Encapsulation | Level 3 | Quantum-safe key exchange |
| **ML-DSA-44** (Dilithium) | Digital Signature | Level 2 | Server identity verification |

---

## ⚠️ Notes

- The XOR encryption used for data transport is **for demonstration only**. A production system would use AES-256-GCM with the shared secret as the key.
- The server handles **one connection at a time** in a loop. It is not designed for production-scale concurrency.
- Ensure `liboqs` C library is properly installed before running. If you see import errors for `oqs`, the C library is missing.

---

## 📜 License

This project uses [liboqs-python](https://github.com/open-quantum-safe/liboqs-python) which is licensed under the MIT License.
