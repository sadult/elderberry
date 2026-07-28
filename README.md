<div align="center">

<img src="assets/logo.png" alt="Elderberry logo" width="140">

# 🍇 ELDERBERRY

### The Terminal AI Super-Client

**One dark, gorgeous TUI. Every AI provider. Full proxy control. Zero browser.**

<img src="assets/banner.png" alt="Elderberry banner" width="100%">

[![Python](https://img.shields.io/badge/Python-3.10%2B-6d28d9?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Textual](https://img.shields.io/badge/Built%20with-Textual-8b5cf6?style=for-the-badge)](https://textual.textualize.io/)
[![Platform](https://img.shields.io/badge/Windows%20%7C%20macOS%20%7C%20Linux-4c1d95?style=for-the-badge)](#-installation)
[![Version](https://img.shields.io/badge/version-2.1.0-a78bfa?style=for-the-badge)](CHANGELOG.md)
[![License](https://img.shields.io/badge/license-PolyForm%20NC%201.0.0-84cc16?style=for-the-badge)](LICENSE)
[![Dependencies](https://img.shields.io/badge/runtime%20deps-2-fde68a?style=for-the-badge)](requirements.txt)

<samp>

```
███████╗██╗     ██████╗ ███████╗██████╗ ██████╗ ███████╗██████╗ ██████╗ ██╗   ██╗
██╔════╝██║     ██╔══██╗██╔════╝██╔══██╗██╔══██╗██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝
█████╗  ██║     ██║  ██║█████╗  ██████╔╝██████╔╝█████╗  ██████╔╝██████╔╝ ╚████╔╝
██╔══╝  ██║     ██║  ██║██╔══╝  ██╔══██╗██╔══██╗██╔══╝  ██╔══██╗██╔══██╗  ╚██╔╝
███████╗███████╗██████╔╝███████╗██║  ██║██████╔╝███████╗██║  ██║██║  ██║   ██║
╚══════╝╚══════╝╚═════╝ ╚══════╝╚═╝  ╚═╝╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝
```

</samp>

[**Quick Start**](#-quick-start) · [**Features**](#-features) · [**Commands**](#-command-reference) · [**Shortcuts**](#-keyboard-shortcuts) · [**Config**](#-configuration) · [**Build EXE**](#-build-a-standalone-windows-exe) · [**FAQ**](#-faq)

</div>

---

## 🍇 What is Elderberry?

**Elderberry** is a single-file, dependency-light **terminal AI client** that turns your console into a full-blown AI workstation.

Most AI clients lock you into one vendor, one web tab, and one network path. Elderberry inverts that. It speaks **Gemini** *and* the **OpenAI-compatible** protocol, so it talks to ChatGPT, OpenRouter, DeepSeek, Claude-via-OpenRouter, LM Studio, Ollama, vLLM, and your own **`9Router`** local gateway — all from the same keyboard-driven interface. And because it ships with a **first-class proxy manager**, it works from networks where the official web apps simply don't load.

It's built with [Textual](https://textual.textualize.io/), so it's a genuine reactive UI — modals, tables, live status bars, mouse support, scrollable panes — rendered entirely in text.

> **Why the name?** The elderberry plant: cream flowers, deep violet berries, green stems. That's the entire color palette of the app — no accident, no filler.

<div align="center">

<!-- 📸 IMAGE SLOT #1 — HERO SCREENSHOT
     Full app window: splash finished, chat feed with one AI reply visible,
     sidebar open. Terminal width ≥ 120 cols. This is the money shot. -->
<img src="assets/screenshot-main.png" alt="Elderberry main chat interface" width="90%">

<sub><i>The main workspace — gradient header, live chat feed, and the session/host/launcher sidebar.</i></sub>

</div>

---

## ✨ Features

### 🧠 Multi-Provider AI Engine
One client, every backend. Elderberry implements **two protocol adapters** and treats every provider as a hot-swappable profile.

| Provider | Protocol | Works out of the box |
|---|---|---|
| **Google Gemini** | Native `generateContent` | ✅ `gemini-flash-latest`, `2.5-flash`, `2.5-pro` |
| **OpenAI / ChatGPT** | `/chat/completions` | ✅ `gpt-4o`, `gpt-4o-mini`, `gpt-4.1`, `o3-mini` |
| **OpenRouter** | OpenAI-compatible | ✅ DeepSeek, Claude Sonnet, Gemini, 300+ models |
| **9Router** (local) | OpenAI-compatible | ✅ `http://localhost:20128/v1` |
| **Anything else** | OpenAI-compatible | ✅ Ollama, LM Studio, vLLM, LiteLLM, custom servers |

Switch mid-conversation with `/use openrouter` — **your context follows you across providers.**

### 🔌 Live Model Discovery
Don't guess model names. Press <kbd>Ctrl</kbd>+<kbd>O</kbd> and Elderberry hits the provider's real `/models` endpoint, filters for chat-capable models, and hands you a searchable picker. For Gemini it even filters by `supportedGenerationMethods` so you never select an embedding-only model by mistake.

### 🛡️ Pro Proxy Manager — *the killer feature*
A genuine networking layer, not an afterthought.

- Store **unlimited named proxies** (HTTP/HTTPS/SOCKS-style URLs)
- **Latency benchmarking** — fires a real request at `generate_204` and reports round-trip in milliseconds
- **Toggle per-proxy** and globally; flip to direct connection instantly
- **Forced isolation** — when the tunnel is off, Elderberry installs an empty `ProxyHandler`, so stray `HTTP_PROXY` environment variables *cannot* hijack your traffic
- Smart URL normalization (`127.0.0.1:2080` → `http://127.0.0.1:2080`)
- Errors tell you *which path failed*: `Network error (via proxy http://…)` vs `(direct connection)`

<div align="center">

<!-- 📸 IMAGE SLOT #2 — PROXY MANAGER MODAL
     Press Ctrl+P. Capture the modal with 2-3 proxies listed and a latency
     result like "142 ms" visible in the status line. -->
<img src="assets/screenshot-proxy.png" alt="Elderberry proxy manager" width="80%">

<sub><i>Ctrl+P — add, test, benchmark, and hot-swap tunnels without leaving the app.</i></sub>

</div>

### 📋 Bulletproof Clipboard
Every AI reply gets a **`⧉ Copy reply`** button — plus **one button per fenced code block** (`⧉ Code 1`, `⧉ Code 2`, …). Copying uses a dual strategy: **OSC-52** terminal escape (works over SSH!) *and* an OS-native fallback (`clip` / `pbcopy` / `wl-copy` / `xclip` / `xsel`). If both fail, it tells you instead of silently doing nothing.

### 🚀 Built-in Launcher
Your terminal becomes a command center. Register any site or app once, launch it forever:

```bash
/add site aistudio https://aistudio.google.com/
/add app vscode code
/open aistudio          # opens in your browser
/open vscode            # spawns the process
/targets                # table of everything registered
```

### 📊 Live Telemetry Sidebar
Three always-on panels: **SESSION** (provider, model, proxy, message count, estimated tokens, start time), **HOST** (user, OS, arch, Python version, CPU cores), and **LAUNCHER** (your registered targets). Toggle with <kbd>Ctrl</kbd>+<kbd>B</kbd>.

Every reply is stamped with its **model, wall-clock latency, and real token count** pulled from the provider's usage metadata.

### ⚙️ Full Inference Control
<kbd>Ctrl</kbd>+<kbd>T</kbd> exposes **system prompt**, **temperature**, **max tokens**, **request timeout**, and **history window** (how many past turns get resent — your token-bill throttle). All persisted to disk.

### 🎨 Markdown-Native Rendering
Replies render through Rich's Markdown engine: real headings, bold, lists, tables, and **syntax-highlighted code blocks** inside rounded violet panels. Not raw text dumps.

### 🧩 More Craft Details
- **Animated splash screen** with 12-row gradient elderberry ASCII art
- **Prompt history** — <kbd>↑</kbd>/<kbd>↓</kbd> through everything you've typed
- **`/retry`** regenerates the last answer without retyping
- **Markdown export** — <kbd>Ctrl</kbd>+<kbd>E</kbd> dumps the full transcript to a timestamped `.md`
- **Masked API keys** in the UI (`AQ.Ab…CL-g`) — screenshot-safe by design
- **Self-healing config** — deep-merges new defaults on upgrade so old config files never break
- **`Ctrl+P` reclaimed** — Textual's command palette is remapped to <kbd>F3</kbd> so the proxy manager owns the shortcut it deserves

---

## ⚡ Quick Start

```bash
git clone https://github.com/sadult/elderberry.git
cd elderberry
pip install -r requirements.txt
python Elderberry.py
```

Then inside the app:

1. Press <kbd>Ctrl</kbd>+<kbd>A</kbd> → paste your API key → **Save**
2. Press <kbd>Ctrl</kbd>+<kbd>O</kbd> → **Fetch live models** → pick one
3. *(Optional)* Press <kbd>Ctrl</kbd>+<kbd>P</kbd> → add your tunnel → **Test**
4. Type. Ship. 🍇

> **Terminal recommendation:** Windows Terminal, iTerm2, Kitty, WezTerm, or Alacritty. You want true-color and OSC-52 support to see Elderberry at full strength.

---

## 📦 Installation

### Requirements

| | |
|---|---|
| **Python** | 3.10 or newer |
| **Runtime deps** | `textual>=0.58`, `rich>=13.0` — that's it |
| **OS** | Windows 10/11, macOS, Linux |
| **Terminal** | True-color, ≥ 100 columns recommended |

### From source

```bash
pip install textual rich
python Elderberry.py
```

### Isolated (recommended)

```bash
python -m venv .venv
# Windows:  .venv\Scripts\activate
# Unix:     source .venv/bin/activate
pip install -r requirements.txt
python Elderberry.py
```

---

## ⌨️ Keyboard Shortcuts

| Shortcut | Action |
|:---:|---|
| <kbd>Ctrl</kbd>+<kbd>A</kbd> | **API Manager** — add/edit/delete providers, keys, endpoints |
| <kbd>Ctrl</kbd>+<kbd>P</kbd> | **Proxy Manager** — add, test, benchmark, toggle tunnels |
| <kbd>Ctrl</kbd>+<kbd>O</kbd> | **Model Picker** — fetch live models & switch |
| <kbd>Ctrl</kbd>+<kbd>T</kbd> | **Settings** — system prompt, temperature, tokens, timeout |
| <kbd>Ctrl</kbd>+<kbd>N</kbd> | New chat (clears context) |
| <kbd>Ctrl</kbd>+<kbd>E</kbd> | Export conversation to Markdown |
| <kbd>Ctrl</kbd>+<kbd>B</kbd> | Toggle sidebar |
| <kbd>Ctrl</kbd>+<kbd>L</kbd> | Clear screen (keeps context) |
| <kbd>F1</kbd> | Help |
| <kbd>F2</kbd> | About & contact |
| <kbd>F3</kbd> | Textual command palette |
| <kbd>↑</kbd> / <kbd>↓</kbd> | Prompt history |
| <kbd>Esc</kbd> | Close any modal |
| <kbd>Ctrl</kbd>+<kbd>Q</kbd> | Quit |

---

## 💬 Command Reference

Type `/help` in-app, or use this table.

### Providers & Models
| Command | Description |
|---|---|
| `/api` | Open the API provider manager |
| `/models` | Open the live model picker |
| `/use <provider>` | Quick-switch active provider |
| `/model <name>` | Set the model for the active provider |

### Inference Tuning
| Command | Description |
|---|---|
| `/settings` | Open the settings modal |
| `/temp <0..2>` | Set temperature |
| `/system <text>` | Set the system prompt |
| `/system show` | Print the current system prompt |
| `/system clear` | Remove the system prompt |

### Conversation
| Command | Description |
|---|---|
| `/new` | Start a fresh conversation |
| `/retry` | Regenerate the last answer |
| `/save` | Export the transcript to Markdown |
| `/clear` | Clear the screen, keep context |

### Network & System
| Command | Description |
|---|---|
| `/proxy` | Open the proxy manager |
| `/sys` | Host, endpoint, model, proxy & config path |

### Launcher
| Command | Description |
|---|---|
| `/open <name>` · `/o <name>` | Launch a saved site or app |
| `/add site <name> <url>` | Register a website |
| `/add app <name> <command>` | Register an executable |
| `/targets` | List all registered targets |

### Meta
| Command | Description |
|---|---|
| `/help` | Full command list |
| `/about` · `/contact` | Developer info & links |
| `/version` | Version and build number |

<div align="center">

<!-- 📸 IMAGE SLOT #3 — API MANAGER OR MODEL PICKER
     Ctrl+A or Ctrl+O. Show the DataTable with several providers and
     MASKED keys. Great place to prove the multi-provider claim visually. -->
<img src="assets/screenshot-api.png" alt="Elderberry API manager" width="80%">

<sub><i>Ctrl+A — every provider in one table, keys masked for safe screenshots.</i></sub>

</div>

---

## 🔧 Configuration

On first launch Elderberry writes **`elderberry_config.json`** next to itself. Edit it in-app (recommended) or by hand.

<details>
<summary><b>📄 Click to view the full config schema</b></summary>

```json
{
  "active_provider": "Gemini",
  "providers": {
    "Gemini": {
      "type": "gemini",
      "base_url": "https://generativelanguage.googleapis.com/v1beta",
      "api_key": "",
      "model": "gemini-flash-latest",
      "models": ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.5-pro"]
    },
    "ChatGPT": {
      "type": "openai",
      "base_url": "https://api.openai.com/v1",
      "api_key": "",
      "model": "gpt-4o-mini",
      "models": ["gpt-4o", "gpt-4o-mini", "gpt-4.1", "o3-mini"]
    }
  },
  "proxy_enabled": true,
  "active_proxy": "Local Tunnel",
  "proxies": {
    "Local Tunnel": { "url": "http://127.0.0.1:2080", "enabled": true }
  },
  "settings": {
    "system_prompt": "You are Elderberry, a sharp, concise and helpful terminal AI assistant.",
    "temperature": 0.7,
    "max_tokens": 4096,
    "timeout": 60,
    "history_window": 24
  },
  "launcher": {
    "sites": { "aistudio": "https://aistudio.google.com/" },
    "apps": { "vscode": "code" }
  }
}
```

| Key | Meaning |
|---|---|
| `type` | `"gemini"` or `"openai"` — selects the protocol adapter |
| `base_url` | API root. Point it at any OpenAI-compatible server |
| `history_window` | How many past messages are resent per request |
| `timeout` | Per-request timeout in seconds |
| `proxy_enabled` | Master switch. `false` forces a direct connection |

</details>

### 🔑 Using environment variables (recommended)

Keys default to environment variables, so you never have to commit a secret:

```bash
export GEMINI_API_KEY="..."
export OPENAI_API_KEY="..."
export OPENROUTER_API_KEY="..."
```

> ⚠️ **`elderberry_config.json` stores API keys in plain text and is already listed in `.gitignore`. Never commit it.**

### 🧩 Connecting a local model (Ollama example)

1. <kbd>Ctrl</kbd>+<kbd>A</kbd> → **Add provider**
2. Name `Ollama`, type `openai`, Base URL `http://localhost:11434/v1`, key blank
3. <kbd>Ctrl</kbd>+<kbd>O</kbd> → **Fetch models** → pick `llama3` (or whatever you've pulled)
4. Turn the proxy **off** so localhost traffic goes direct

---

## 🏗️ Build a Standalone Windows EXE

Ship a single `.exe` with a real icon and full version metadata — no Python required on the target machine.

### One-click
```bat
build_exe.bat
```

### Manual
```bat
pyinstaller --clean --onefile --name Elderberry ^
            --icon elderberry.ico ^
            --version-file version_info.txt ^
            Elderberry.py
```

Output lands in **`dist\Elderberry.exe`**. Right-click → *Properties* → *Details* shows the embedded product name, version, and copyright.

> ⚠️ **Do NOT add `--noconsole`.** Elderberry *is* a terminal app — hiding the console kills the UI.

---

## 🏛️ Architecture

One file. Zero magic. ~1,600 lines of readable Python.

```
Elderberry.py
│
├── ⚙️  CONFIG LAYER
│   ├── DEFAULT_CONFIG          # shipped defaults
│   ├── _deep_merge()           # upgrade-safe config migration
│   └── load_config / save_config
│
├── 🌐 NETWORK CORE            # pure stdlib urllib — no requests, no httpx
│   ├── build_opener()          # proxy injection & forced isolation
│   ├── http_request()          # (ok, data, error) — never raises at callers
│   └── test_proxy()            # real latency benchmark
│
├── 🧠 AI ADAPTERS
│   ├── call_ai()               # gemini ⇄ openai protocol branching
│   └── fetch_models()          # live model discovery per protocol
│
├── 🎨 PRESENTATION
│   ├── ELDERBERRY PALETTE      # 17 named colors from the real plant
│   ├── splash_art / gradient_title / about_art
│   └── CSS                     # Textual stylesheet
│
└── 🖥️  SCREENS
    ├── SplashScreen            # animated boot sequence
    ├── MainScreen              # chat + sidebar + command router
    ├── APIManagerScreen        # provider CRUD
    ├── ModelPickerScreen       # live model browser
    ├── ProxyManagerScreen      # tunnel CRUD + benchmarking
    ├── SettingsScreen          # inference parameters
    └── AboutScreen             # credits & contact
```

**Design decisions worth stealing:**
- **Stdlib-only networking.** No `requests`, no `httpx` — smaller EXE, fewer supply-chain surfaces.
- **Errors as values.** `http_request()` returns `(ok, data, error)` instead of raising, so the UI never dies on a bad response.
- **Non-blocking inference.** Textual `@work` workers keep the UI at full framerate while requests are in flight.
- **Protocol, not vendor.** Adding a provider is a config entry, not a code change.

---

## 🎨 Design System

The palette is derived from the actual *Sambucus* plant.

| Swatch | Hex | Role |
|:---:|---|---|
| ![#0d0813](https://placehold.co/18x18/0d0813/0d0813.png) | `#0d0813` | Background — near-black plum |
| ![#181022](https://placehold.co/18x18/181022/181022.png) | `#181022` | Surface — dark violet |
| ![#c4b5fd](https://placehold.co/18x18/c4b5fd/c4b5fd.png) | `#c4b5fd` | Berry 1 — lightest |
| ![#8b5cf6](https://placehold.co/18x18/8b5cf6/8b5cf6.png) | `#8b5cf6` | Berry 3 — primary accent |
| ![#4c1d95](https://placehold.co/18x18/4c1d95/4c1d95.png) | `#4c1d95` | Berry 7 — darkest |
| ![#84cc16](https://placehold.co/18x18/84cc16/84cc16.png) | `#84cc16` | Leaf — success & stems |
| ![#fde68a](https://placehold.co/18x18/fde68a/fde68a.png) | `#fde68a` | Elderflower — highlights |
| ![#ede9fe](https://placehold.co/18x18/ede9fe/ede9fe.png) | `#ede9fe` | Text |

### Assets

| File | Size | Use |
|---|---|---|
| `elderberry.ico` | 7 sizes, 16→256 | Windows EXE icon |
| `elderberry.png` | 512×512 RGBA | README, docs, social |
| `assets/logo.png` | 512×512 | Repo header |
| `assets/banner.png` | 1280×640 | **GitHub social preview** — set it in *Settings → General → Social preview* |

---

## 🗺️ Roadmap

- [ ] Token-by-token **streaming** responses
- [ ] Persistent, searchable **conversation history**
- [ ] **Attachments** — feed local files into the context
- [ ] Vision support for multimodal models
- [ ] Saved **prompt library** / reusable personas
- [ ] Per-provider cost estimation
- [ ] Theme engine (bring your own palette)
- [ ] `pipx install elderberry`

Got an idea? [Open an issue](https://github.com/sadult/elderberry/issues).

---

## ❓ FAQ

<details>
<summary><b>The colors and box-drawing characters look broken.</b></summary>
<br>
Your terminal lacks true-color or Unicode support. On Windows use <b>Windows Terminal</b> (not <code>cmd.exe</code>). On Linux/macOS use iTerm2, Kitty, WezTerm, or Alacritty. Also ensure your locale is UTF-8.
</details>

<details>
<summary><b>Copy buttons do nothing.</b></summary>
<br>
Elderberry tries OSC-52 first, then an OS clipboard tool. On headless Linux install one: <code>sudo apt install xclip</code> or <code>wl-clipboard</code>. Over SSH, enable clipboard-write in your terminal's settings.
</details>

<details>
<summary><b>"Network error (via proxy …)" — what now?</b></summary>
<br>
The tunnel isn't reachable. Press <kbd>Ctrl</kbd>+<kbd>P</kbd> and hit <b>Test</b> to benchmark it. If it fails, disable the proxy to fall back to a direct connection. Note that <b>localhost providers should always run with the proxy off.</b>
</details>

<details>
<summary><b>Can I use it with a self-hosted model?</b></summary>
<br>
Yes — any server exposing an OpenAI-compatible <code>/chat/completions</code> endpoint. Ollama, LM Studio, vLLM, LiteLLM, llama.cpp server, text-generation-webui. Just set <code>base_url</code>.
</details>

<details>
<summary><b>Where is my data stored? Does it phone home?</b></summary>
<br>
Everything lives in <code>elderberry_config.json</code> beside the script. Elderberry has <b>no telemetry, no analytics, no update checks</b>. It only ever contacts the API endpoints you configure.
</details>

<details>
<summary><b>Why is the model picker empty?</b></summary>
<br>
Live discovery needs a valid API key and a reachable endpoint. Add the key in <kbd>Ctrl</kbd>+<kbd>A</kbd> first, then re-fetch. Some gateways don't implement <code>/models</code> — in that case type the model name directly with <code>/model &lt;name&gt;</code>.
</details>

---

## 🤝 Contributing

Issues and pull requests are welcome.

1. Fork and branch: `git checkout -b feature/my-feature`
2. Keep it **stdlib-only** for networking and match the existing style
3. Test on at least one Windows and one Unix terminal
4. Open a PR describing the change and how you verified it

---

## 🔒 Security

Never commit `elderberry_config.json` or any file containing an API key. If you believe you've leaked a key, **revoke and rotate it immediately** at your provider's console. See [SECURITY.md](SECURITY.md).

---

## 📄 License

Released under the **[PolyForm Noncommercial License 1.0.0](LICENSE)**.

Free for personal use, research, education, and other noncommercial purposes. Commercial use requires permission — reach out below.

---

## 👤 Author

<div align="center">

**Mersad Shahidi** · `@Bitologist`

[![GitHub](https://img.shields.io/badge/GitHub-sadult-181717?style=for-the-badge&logo=github)](https://github.com/sadult)
[![Telegram](https://img.shields.io/badge/Telegram-@Bitologist-229ED9?style=for-the-badge&logo=telegram&logoColor=white)](https://t.me/Bitologist)
[![Email](https://img.shields.io/badge/Email-themersad@gmail.com-EA4335?style=for-the-badge&logo=gmail&logoColor=white)](mailto:themersad@gmail.com)

*In-app: press <kbd>F2</kbd> or type `/about`.*

---

### If Elderberry saved you a browser tab, drop a ⭐

<sub>Made with 🍇 and far too many hours in a terminal.</sub>

</div>
