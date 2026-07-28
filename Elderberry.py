#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
╔════════════════════════════════════════════════════════════════╗
║   ELDERBERRY · Terminal AI Super-Client                        ║
║   Multi-provider AI · Pro Proxy Manager · Session Tools        ║
║   Author: Mersad Shahidi (@Bitologist)                         ║
╚════════════════════════════════════════════════════════════════╝

Requirements:  pip install textual rich
Run:           python Elderberry.py
"""

from __future__ import annotations

import os
import re
import json
import time
import asyncio
import platform
import webbrowser
import subprocess
import getpass
import urllib.request
import urllib.error
from datetime import datetime

from textual.app import App, ComposeResult
from textual.binding import Binding
from textual.containers import Vertical, Horizontal, Center, Middle, VerticalScroll
from textual.screen import Screen, ModalScreen
from textual.widgets import (
    Header, Footer, Static, Input, Button, RichLog, Label, DataTable,
)
from textual import work

from rich.panel import Panel
from rich.table import Table
from rich.markdown import Markdown
from rich.markup import escape
from rich.box import ROUNDED, HEAVY

APP_VERSION = "2.1.0"
APP_BUILD = "2026.07.04"
CONFIG_FILE = "elderberry_config.json"

# ───────────────────── DEVELOPER / CONTACT ─────────────────────
# Edit these to your own links — shown in the About screen (F2 / /about).
DEV_NAME     = "Mersad Shahidi"
DEV_HANDLE   = "@Bitologist"
DEV_EMAIL    = "themersad@gmail.com"
DEV_GITHUB   = "https://github.com/sadult/elderberry"
DEV_TELEGRAM = "https://t.me/Bitologist"

# ───────────────────── ELDERBERRY PALETTE ─────────────────────
# Inspired by the real plant: deep violet berries, green stems, cream flowers.
C_BG      = "#0d0813"   # near-black plum
C_SURFACE = "#181022"   # dark violet surface
C_BERRY_1 = "#c4b5fd"   # lightest berry
C_BERRY_2 = "#a78bfa"
C_BERRY_3 = "#8b5cf6"
C_BERRY_4 = "#7c3aed"
C_BERRY_5 = "#6d28d9"
C_BERRY_6 = "#5b21b6"
C_BERRY_7 = "#4c1d95"   # darkest berry
C_LEAF    = "#84cc16"   # elder leaf
C_LEAF_D  = "#65a30d"   # dark leaf / stem
C_FLOWER  = "#fde68a"   # elderflower cream
C_TEXT    = "#ede9fe"
C_DIM     = "#8d80a8"
C_OK      = "#22c55e"
C_WARN    = "#f59e0b"
C_ERR     = "#f43f5e"

# ───────────────────── DEFAULT CONFIG ─────────────────────
DEFAULT_CONFIG = {
    "active_provider": "Gemini",
    "providers": {
        "Gemini": {
            "type": "gemini",
            "base_url": "https://generativelanguage.googleapis.com/v1beta",
            "api_key": os.environ.get("GEMINI_API_KEY", ""),
            "model": "gemini-flash-latest",
            "models": ["gemini-flash-latest", "gemini-2.5-flash", "gemini-2.5-pro"],
        },
        "ChatGPT": {
            "type": "openai",
            "base_url": "https://api.openai.com/v1",
            "api_key": os.environ.get("OPENAI_API_KEY", ""),
            "model": "gpt-4o-mini",
            "models": ["gpt-4o", "gpt-4o-mini", "gpt-4.1", "o3-mini"],
        },
        "OpenRouter": {
            "type": "openai",
            "base_url": "https://openrouter.ai/api/v1",
            "api_key": os.environ.get("OPENROUTER_API_KEY", ""),
            "model": "deepseek/deepseek-chat",
            "models": ["deepseek/deepseek-chat", "anthropic/claude-sonnet-4", "google/gemini-2.5-flash"],
        },
        "9Router": {
            "type": "openai",
            "base_url": "http://localhost:20128/v1",
            "api_key": "",
            "model": "glm-5.2",
            "models": ["glm-5.2"],
        },
    },
    "proxy_enabled": True,
    "active_proxy": "Local Tunnel",
    "proxies": {
        "Local Tunnel": {"url": "http://127.0.0.1:2080", "enabled": True},
    },
    "settings": {
        "system_prompt": "You are Elderberry, a sharp, concise and helpful terminal AI assistant.",
        "temperature": 0.7,
        "max_tokens": 4096,
        "timeout": 60,
        "history_window": 24,
    },
    "launcher": {
        "sites": {
            "aistudio": "https://aistudio.google.com/",
            "9router": "http://localhost:20128/dashboard",
            "chatgpt": "https://chat.openai.com/",
        },
        "apps": {
            "vscode": "code",
        },
    },
}


def _deep_merge(defaults: dict, loaded: dict) -> dict:
    """Merge loaded config over defaults so new keys appear after upgrades."""
    out = {}
    for key, dval in defaults.items():
        if key in loaded:
            lval = loaded[key]
            if isinstance(dval, dict) and isinstance(lval, dict) and key == "settings":
                out[key] = {**dval, **lval}
            else:
                out[key] = lval
        else:
            out[key] = dval
    for key, lval in loaded.items():
        if key not in out:
            out[key] = lval
    return out


def load_config() -> dict:
    if os.path.exists(CONFIG_FILE):
        try:
            with open(CONFIG_FILE, "r", encoding="utf-8") as f:
                return _deep_merge(DEFAULT_CONFIG, json.load(f))
        except Exception:
            return json.loads(json.dumps(DEFAULT_CONFIG))
    cfg = json.loads(json.dumps(DEFAULT_CONFIG))
    save_config(cfg)
    return cfg


def save_config(cfg: dict) -> None:
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=4, ensure_ascii=False)


def active_provider(cfg: dict):
    return cfg["providers"].get(cfg.get("active_provider", ""))


def mask_key(key: str) -> str:
    if not key:
        return "—"
    if len(key) <= 10:
        return "•" * len(key)
    return key[:5] + "…" + key[-4:]


# ───────────────────── NETWORK CORE ─────────────────────

def _normalize_proxy_url(url: str) -> str:
    url = url.strip()
    if url and "://" not in url:
        url = "http://" + url
    return url


def get_active_proxy(cfg: dict):
    """Return the active proxy dict if the tunnel is on, else None (direct)."""
    if not cfg.get("proxy_enabled", False):
        return None
    proxy = cfg.get("proxies", {}).get(cfg.get("active_proxy", ""))
    if proxy and proxy.get("enabled", True) and proxy.get("url"):
        return proxy
    return None


def build_opener(cfg: dict) -> urllib.request.OpenerDirector:
    proxy = get_active_proxy(cfg)
    if proxy:
        url = _normalize_proxy_url(proxy["url"])
        handler = urllib.request.ProxyHandler({"http": url, "https": url})
    else:
        handler = urllib.request.ProxyHandler({})  # force direct, ignore env vars
    return urllib.request.build_opener(handler)


def http_request(cfg: dict, url: str, method: str = "GET", headers: dict | None = None,
                 payload: dict | None = None, timeout: int | None = None):
    """Returns (ok, data, error_text)."""
    data = json.dumps(payload).encode("utf-8") if payload is not None else None
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    opener = build_opener(cfg)
    timeout = timeout or int(cfg["settings"].get("timeout", 60))
    try:
        with opener.open(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8", "replace")
            try:
                return True, json.loads(body), None
            except json.JSONDecodeError:
                return True, body, None
    except urllib.error.HTTPError as e:
        try:
            body = e.read().decode("utf-8", "replace")
        except Exception:
            body = ""
        return False, None, "HTTP " + str(e.code) + " — " + body[:600]
    except urllib.error.URLError as e:
        proxy = get_active_proxy(cfg)
        via = " (via proxy " + proxy["url"] + ")" if proxy else " (direct connection)"
        return False, None, "Network error" + via + ": " + str(e.reason)
    except Exception as e:
        return False, None, "Unexpected error: " + str(e)


def call_ai(cfg: dict, messages: list) -> dict:
    """Send chat messages to the active provider. Returns a result dict."""
    prov_name = cfg.get("active_provider", "")
    p = active_provider(cfg)
    if not p:
        return {"ok": False, "error": "No active provider configured. Open the API Manager (Ctrl+A)."}
    s = cfg["settings"]
    model = p.get("model", "")
    base = p.get("base_url", "").rstrip("/")
    started = time.monotonic()

    if p.get("type") == "gemini":
        url = base + "/models/" + model + ":generateContent"
        contents = [
            {"role": ("model" if m["role"] == "assistant" else "user"),
             "parts": [{"text": m["content"]}]}
            for m in messages
        ]
        payload = {
            "contents": contents,
            "generationConfig": {
                "temperature": float(s.get("temperature", 0.7)),
                "maxOutputTokens": int(s.get("max_tokens", 4096)),
            },
        }
        if s.get("system_prompt"):
            payload["systemInstruction"] = {"parts": [{"text": s["system_prompt"]}]}
        headers = {"Content-Type": "application/json", "X-goog-api-key": p.get("api_key", "")}
        ok, data, err = http_request(cfg, url, "POST", headers, payload)
        elapsed = time.monotonic() - started
        if not ok:
            return {"ok": False, "error": err, "elapsed": elapsed}
        try:
            parts = data["candidates"][0]["content"]["parts"]
            text = "".join(part.get("text", "") for part in parts)
            tokens = (data.get("usageMetadata") or {}).get("totalTokenCount")
            return {"ok": True, "text": text, "model": model, "provider": prov_name,
                    "elapsed": elapsed, "tokens": tokens}
        except (KeyError, IndexError, TypeError):
            return {"ok": False, "elapsed": elapsed,
                    "error": "Could not parse Gemini response:\n" + json.dumps(data, indent=2)[:600]}

    # OpenAI-compatible (ChatGPT / OpenRouter / 9Router / any local server)
    url = base + "/chat/completions"
    msgs = []
    if s.get("system_prompt"):
        msgs.append({"role": "system", "content": s["system_prompt"]})
    msgs.extend(messages)
    payload = {
        "model": model,
        "messages": msgs,
        "temperature": float(s.get("temperature", 0.7)),
        "max_tokens": int(s.get("max_tokens", 4096)),
    }
    headers = {"Content-Type": "application/json"}
    if p.get("api_key"):
        headers["Authorization"] = "Bearer " + p["api_key"]
    ok, data, err = http_request(cfg, url, "POST", headers, payload)
    elapsed = time.monotonic() - started
    if not ok:
        return {"ok": False, "error": err, "elapsed": elapsed}
    try:
        text = data["choices"][0]["message"]["content"]
        tokens = (data.get("usage") or {}).get("total_tokens")
        return {"ok": True, "text": text, "model": model, "provider": prov_name,
                "elapsed": elapsed, "tokens": tokens}
    except (KeyError, IndexError, TypeError):
        return {"ok": False, "elapsed": elapsed,
                "error": "Could not parse response:\n" + json.dumps(data, indent=2)[:600]}


def fetch_models(cfg: dict, provider_name: str):
    """Query the provider's live /models endpoint. Returns (ok, models_or_error)."""
    p = cfg["providers"].get(provider_name)
    if not p:
        return False, "Provider '" + provider_name + "' not found."
    base = p.get("base_url", "").rstrip("/")
    if p.get("type") == "gemini":
        headers = {"X-goog-api-key": p.get("api_key", "")}
        ok, data, err = http_request(cfg, base + "/models", "GET", headers)
        if not ok:
            return False, err
        models = []
        for m in data.get("models", []):
            methods = m.get("supportedGenerationMethods", [])
            if not methods or "generateContent" in methods:
                name = m.get("name", "").split("/")[-1]
                if name:
                    models.append(name)
        return True, models
    headers = {}
    if p.get("api_key"):
        headers["Authorization"] = "Bearer " + p["api_key"]
    ok, data, err = http_request(cfg, base + "/models", "GET", headers)
    if not ok:
        return False, err
    try:
        return True, sorted(d["id"] for d in data.get("data", []))
    except (KeyError, TypeError):
        return False, "Endpoint did not return a standard model list."


def test_proxy(proxy_url: str, timeout: int = 10):
    """Send a real request through the proxy and measure latency."""
    url = _normalize_proxy_url(proxy_url)
    handler = urllib.request.ProxyHandler({"http": url, "https": url})
    opener = urllib.request.build_opener(handler)
    req = urllib.request.Request("https://www.gstatic.com/generate_204")
    started = time.monotonic()
    try:
        with opener.open(req, timeout=timeout):
            pass
        ms = (time.monotonic() - started) * 1000
        return True, "%.0f ms" % ms
    except Exception as e:
        return False, str(e)[:120]


# ───────────────────── ASCII ART ─────────────────────

ELDER_LINES = [
    "███████╗██╗     ██████╗ ███████╗██████╗ ",
    "██╔════╝██║     ██╔══██╗██╔════╝██╔══██╗",
    "█████╗  ██║     ██║  ██║█████╗  ██████╔╝",
    "██╔══╝  ██║     ██║  ██║██╔══╝  ██╔══██╗",
    "███████╗███████╗██████╔╝███████╗██║  ██║",
    "╚══════╝╚══════╝╚═════╝ ╚══════╝╚═╝  ╚═╝",
]
BERRY_LINES = [
    "██████╗ ███████╗██████╗ ██████╗ ██╗   ██╗",
    "██╔══██╗██╔════╝██╔══██╗██╔══██╗╚██╗ ██╔╝",
    "██████╔╝█████╗  ██████╔╝██████╔╝ ╚████╔╝ ",
    "██╔══██╗██╔══╝  ██╔══██╗██╔══██╗  ╚██╔╝  ",
    "██████╔╝███████╗██║  ██║██║  ██║   ██║   ",
    "╚═════╝ ╚══════╝╚═╝  ╚═╝╚═╝  ╚═╝   ╚═╝   ",
]
NAME_COLORS = [
    C_BERRY_1, C_BERRY_2, C_BERRY_3, C_BERRY_4, C_BERRY_5, C_BERRY_6,
    C_BERRY_2, C_BERRY_3, C_BERRY_4, C_BERRY_5, C_BERRY_6, C_BERRY_7,
]
# An elderberry cluster: cream flowers on top, violet berries, green stem.
BERRY_ART = [
    ("       ✿   ✿   ✿     ", C_FLOWER),
    ("    ✿   ╲  │  ╱   ✿  ", C_FLOWER),
    ("      ╲  ╲ │ ╱  ╱    ", C_LEAF),
    ("       ●●  ��  ●●     ", C_BERRY_1),
    ("     ●● ●● ● ●● ●●   ", C_BERRY_2),
    ("    ● ●● ● ● ● ●● ●  ", C_BERRY_3),
    ("    ●● ● ●● ●● ● ●●  ", C_BERRY_4),
    ("     ● ●● ● ● ●● ●   ", C_BERRY_5),
    ("      ●● ● ● ● ●●    ", C_BERRY_6),
    ("        ●● ● ●●      ", C_BERRY_7),
    ("          ╲│╱        ", C_LEAF_D),
    ("           │         ", C_LEAF_D),
]


def splash_art() -> str:
    name_lines = ELDER_LINES + BERRY_LINES
    rows = []
    for i in range(12):
        art_text, art_color = BERRY_ART[i]
        rows.append(
            "[bold " + art_color + "]" + art_text.ljust(22) + "[/]  "
            "[bold " + NAME_COLORS[i] + "]" + name_lines[i] + "[/]"
        )
    rows.append("")
    rows.append(
        "  [bold " + C_TEXT + "]T E R M I N A L   A I   S U P E R - C L I E N T[/]"
        "   [" + C_DIM + "]v" + APP_VERSION + " · by Mersad Shahidi[/]"
    )
    return "\n".join(rows)


def gradient_title() -> str:
    letters = "ELDERBERRY"
    cols = [C_BERRY_1, C_BERRY_2, C_BERRY_3, C_BERRY_4, C_BERRY_5,
            C_BERRY_6, C_BERRY_5, C_BERRY_4, C_BERRY_3, C_BERRY_2]
    return " ".join(
        "[bold " + c + "]" + ch + "[/]" for ch, c in zip(letters, cols)
    )


def proxy_summary(cfg: dict) -> str:
    if not cfg.get("proxy_enabled", False):
        return "[" + C_DIM + "]direct[/]"
    name = cfg.get("active_proxy", "")
    p = cfg.get("proxies", {}).get(name)
    if not p:
        return "[" + C_WARN + "]not set[/]"
    if not p.get("enabled", True):
        return "[" + C_WARN + "]" + escape(name) + " (off)[/]"
    return "[" + C_OK + "]" + escape(name) + "[/]"


# ───────────────────── CSS ─────────────────────

CSS = """
Screen { background: #0d0813; color: #ede9fe; }

/* ── Splash ── */
#splash-root { align: center middle; }
#splash-art { width: auto; }
#splash-log { width: auto; margin-top: 1; color: #a78bfa; }

/* ── Main layout ── */
#main-layout { height: 100%; }
#chat-container { width: 1fr; height: 100%; padding: 0 1; }
#header-box { height: auto; }
#chat-log {
    height: 1fr; background: #0d0813; padding: 0 1;
    scrollbar-color: #7c3aed; scrollbar-size: 1 1;
}
#chat-log Static { height: auto; }
.msg-actions { height: auto; margin: 0 0 1 1; }
.msg-actions Button {
    min-width: 4; width: auto; height: 1; border: none;
    background: #181022; color: #a78bfa; margin-right: 1; text-style: none;
}
.msg-actions Button:hover { background: #5b21b6; color: #ede9fe; }
#typing-indicator { height: 1; color: #a78bfa; text-style: italic; display: none; }
#typing-indicator.-active { display: block; }
#user-input {
    dock: bottom; border: tall #5b21b6; background: #181022; color: #ede9fe;
}
#user-input:focus { border: tall #a78bfa; }

/* ── Sidebar ── */
#sidebar {
    width: 40; height: 100%; background: #181022;
    border-left: heavy #6d28d9; padding: 1 2; display: none;
}
#sidebar.-active { display: block; }
.sidebar-title {
    color: #c4b5fd; text-style: bold; margin-top: 1;
    border-bottom: solid #5b21b6;
}

/* ── Dialogs ── */
APIManagerScreen, ProxyManagerScreen, ModelPickerScreen, SettingsScreen, AboutScreen {
    align: center middle;
}
.dialog {
    width: 96; max-width: 100%; height: auto; max-height: 95%;
    border: double #8b5cf6; background: #181022; padding: 1 2;
}
.dialog-title { color: #c4b5fd; text-style: bold; margin-bottom: 1; }
.dialog-hint { color: #8d80a8; margin-bottom: 1; }
.dialog Input {
    border: tall #4c1d95; background: #0d0813; color: #ede9fe; margin-bottom: 0;
}
.dialog Input:focus { border: tall #a78bfa; }
.form-row { height: auto; }
.form-row Input { width: 1fr; }
.btn-row { height: auto; margin-top: 1; }
.btn-row Button { width: auto; min-width: 8; margin-right: 1; }
.status-line { margin-top: 1; color: #a78bfa; }
#about-text { margin-top: 1; }
DataTable { background: #0d0813; height: 9; margin-bottom: 1; }
Button { text-style: bold; }
"""


# ───────────────────── SPLASH SCREEN ─────────────────────

class SplashScreen(Screen):
    """Startup screen: elderberry art + real config status. No fake steps."""

    def compose(self) -> ComposeResult:
        with Center(id="splash-root"):
            with Middle():
                yield Static(splash_art(), id="splash-art")
                yield Static("", id="splash-log")

    def on_mount(self) -> None:
        self._done = False
        self._entered = False
        self.run_boot()

    @work(exclusive=True)
    async def run_boot(self) -> None:
        cfg = self.app.cfg
        log = self.query_one("#splash-log", Static)
        prov = active_provider(cfg) or {}
        proxy = get_active_proxy(cfg)
        if proxy:
            proxy_line = ("[" + C_BERRY_2 + "]◈[/] Proxy tunnel [bold " + C_OK + "]ON[/] "
                          "[" + C_DIM + "]·[/] " + escape(proxy["url"]))
        else:
            proxy_line = ("[" + C_BERRY_2 + "]◈[/] Proxy tunnel [bold " + C_DIM + "]OFF[/] "
                          "[" + C_DIM + "]· direct connection[/]")
        steps = [
            "[" + C_BERRY_2 + "]◈[/] Config loaded [" + C_DIM + "]·[/] "
            + str(len(cfg["providers"])) + " providers · "
            + str(len(cfg["proxies"])) + " proxies",
            "[" + C_BERRY_2 + "]◈[/] Provider [bold]" + escape(cfg.get("active_provider", "—"))
            + "[/] [" + C_DIM + "]·[/] model [bold]" + escape(prov.get("model", "—")) + "[/]",
            proxy_line,
            "[bold " + C_LEAF + "]◈ System ready.[/]",
        ]
        text = ""
        for line in steps:
            text += line + "\n"
            log.update(text)
            await asyncio.sleep(0.35)
        self._done = True
        # Blink the continue prompt until the user presses a key.
        prompt = ("[bold " + C_FLOWER + "]  ▶  P R E S S   A N Y   K E Y   "
                  "T O   C O N T I N U E  ◀[/]")
        visible = True
        while not self._entered:
            log.update(text + "\n" + (prompt if visible else ""))
            visible = not visible
            await asyncio.sleep(0.55)

    def on_key(self, event) -> None:
        if getattr(self, "_done", False):
            self.enter_app()

    def enter_app(self) -> None:
        if not self._entered:
            self._entered = True
            self.app.switch_screen(MainScreen())


# ───────────────────── MAIN SCREEN ─────────────────────

# ───────────────────── CLIPBOARD ─────────────────────

CODE_BLOCK_RE = re.compile(r"```[^\n]*\n(.*?)```", re.S)


def extract_code_blocks(markdown_text: str) -> list:
    """Contents of all fenced ``` code blocks in a markdown string."""
    return [m.strip("\n") for m in CODE_BLOCK_RE.findall(markdown_text)]


def copy_text_to_clipboard(app, text: str) -> bool:
    """Copy via the terminal (OSC-52) plus an OS-level fallback. True if any path worked."""
    done = False
    try:
        app.copy_to_clipboard(text)  # OSC-52: Windows Terminal, iTerm2, kitty…
        done = True
    except Exception:
        pass
    try:
        system = platform.system()
        if system == "Windows":
            subprocess.run(["clip"], input=("\ufeff" + text).encode("utf-16-le"),
                           check=True, timeout=4)
            done = True
        elif system == "Darwin":
            subprocess.run(["pbcopy"], input=text.encode("utf-8"), check=True, timeout=4)
            done = True
        else:
            for cmd in (["wl-copy"], ["xclip", "-selection", "clipboard"],
                        ["xsel", "-b", "-i"]):
                try:
                    subprocess.run(cmd, input=text.encode("utf-8"), check=True, timeout=4)
                    done = True
                    break
                except Exception:
                    continue
    except Exception:
        pass
    return done


class MainScreen(Screen):
    BINDINGS = [
        ("ctrl+a", "api_manager", "APIs"),
        # priority=True → wins over Textual's built-in Ctrl+P command palette
        Binding("ctrl+p", "proxy_manager", "Proxy", priority=True),
        ("ctrl+o", "model_picker", "Models"),
        ("ctrl+t", "settings", "Settings"),
        ("ctrl+n", "new_chat", "New Chat"),
        ("ctrl+e", "export_chat", "Export"),
        ("ctrl+b", "toggle_sidebar", "Sidebar"),
        ("ctrl+l", "clear_log", "Clear"),
        ("f1", "show_help", "Help"),
        ("f2", "about", "About"),
        ("ctrl+q", "quit_app", "Exit"),
    ]

    def __init__(self) -> None:
        super().__init__()
        self.messages = []
        self.prompt_history = []
        self.history_index = 0
        self.is_busy = False
        self.session_started = datetime.now()

    # ── Layout ──
    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="main-layout"):
            with Vertical(id="chat-container"):
                yield Static(id="header-box")
                yield VerticalScroll(id="chat-log")
                yield Label("", id="typing-indicator")
                yield Input(
                    placeholder="💬 Message Elderberry…   ( /help for commands )",
                    id="user-input",
                )
            with Vertical(id="sidebar"):
                yield Label("◈ SESSION", classes="sidebar-title")
                yield Static(id="sb-session")
                yield Label("◈ HOST", classes="sidebar-title")
                yield Static(id="sb-host")
                yield Label("◈ LAUNCHER", classes="sidebar-title")
                yield Static(id="sb-launcher")
        yield Footer()

    def on_mount(self) -> None:
        self.refresh_status()
        cfg = self.app.cfg
        self.chat_write(Panel(
            "[" + C_TEXT + "]Welcome to [bold]ELDERBERRY[/] — your terminal AI super-client.[/]\n"
            "[" + C_DIM + "]•[/] [bold " + C_BERRY_2 + "]Ctrl+A[/] API manager   "
            "[" + C_DIM + "]•[/] [bold " + C_BERRY_2 + "]Ctrl+P[/] proxy manager   "
            "[" + C_DIM + "]•[/] [bold " + C_BERRY_2 + "]Ctrl+O[/] model picker\n"
            "[" + C_DIM + "]•[/] Type a message to chat, or [bold " + C_BERRY_2 + "]/help[/] for all commands.",
            title="[bold " + C_BERRY_2 + "]❖ " + escape(cfg.get("active_provider", "")) + " ready[/]",
            border_style=C_BERRY_4, box=ROUNDED,
        ))
        self.query_one("#user-input", Input).focus()

    # ── Chat feed helpers ──
    def chat_write(self, renderable) -> None:
        feed = self.query_one("#chat-log", VerticalScroll)
        feed.mount(Static(renderable, classes="chat-item"))
        self.call_after_refresh(lambda: feed.scroll_end(animate=False))

    def chat_write_ai(self, result: dict) -> None:
        """AI answer panel + copy buttons for the whole reply and each code block."""
        feed = self.query_one("#chat-log", VerticalScroll)
        text = result["text"]
        tok = " · " + str(result["tokens"]) + " tok" if result.get("tokens") else ""
        panel = Panel(
            Markdown(text),
            title="[bold " + C_BERRY_1 + "]🍇 Elderberry[/]",
            subtitle="[" + C_DIM + "]" + escape(result.get("model", ""))
                     + " · %.1fs" % result.get("elapsed", 0) + tok + "[/]",
            border_style=C_BERRY_4, box=ROUNDED,
        )
        feed.mount(Static(panel, classes="chat-item"))
        buttons = []
        btn = Button("⧉ Copy reply", classes="copy-btn")
        btn.copy_payload = text
        btn.copy_label = "reply"
        buttons.append(btn)
        for i, code in enumerate(extract_code_blocks(text), start=1):
            cbtn = Button("⧉ Code " + str(i), classes="copy-btn")
            cbtn.copy_payload = code
            cbtn.copy_label = "code block " + str(i)
            buttons.append(cbtn)
        feed.mount(Horizontal(*buttons, classes="msg-actions"))
        self.call_after_refresh(lambda: feed.scroll_end(animate=False))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        payload = getattr(event.button, "copy_payload", None)
        if payload is None:
            return
        event.stop()
        ok = copy_text_to_clipboard(self.app, payload)
        label = getattr(event.button, "copy_label", "text")
        if ok:
            self.log_info("Copied " + label + " to clipboard ✓")
        else:
            self.log_error("Could not reach a clipboard — your terminal may not support OSC-52.")
        self.query_one("#user-input", Input).focus()

    # ── Status / sidebar ──
    def refresh_status(self) -> None:
        cfg = self.app.cfg
        p = active_provider(cfg) or {}
        s = cfg["settings"]
        header = (
            " " + gradient_title()
            + "   [" + C_DIM + "]v" + APP_VERSION + " · AI Super-Client[/]\n"
            + " [" + C_DIM + "]provider[/] [bold " + C_BERRY_1 + "]"
            + escape(cfg.get("active_provider", "—")) + "[/]"
            + "   [" + C_DIM + "]model[/] [bold " + C_BERRY_1 + "]"
            + escape(p.get("model", "—")) + "[/]"
            + "   [" + C_DIM + "]proxy[/] " + proxy_summary(cfg)
            + "   [" + C_DIM + "]temp[/] [bold]" + str(s.get("temperature")) + "[/]"
            + "   [" + C_DIM + "]msgs[/] [bold]" + str(len(self.messages)) + "[/]"
        )
        self.query_one("#header-box", Static).update(
            Panel(header, border_style=C_BERRY_5, box=HEAVY, padding=(0, 1))
        )

        est_tokens = sum(len(m["content"]) for m in self.messages) // 4
        proxy = get_active_proxy(cfg)
        proxy_text = escape(proxy["url"]) if proxy else "[" + C_DIM + "]direct[/]"
        self.query_one("#sb-session", Static).update(
            "Provider : [bold " + C_BERRY_1 + "]" + escape(cfg.get("active_provider", "—")) + "[/]\n"
            "Model    : [bold " + C_BERRY_1 + "]" + escape(p.get("model", "—")) + "[/]\n"
            "Proxy    : " + proxy_text + "\n"
            "Messages : " + str(len(self.messages)) + "\n"
            "~Tokens  : " + str(est_tokens) + "\n"
            "Started  : " + self.session_started.strftime("%H:%M:%S")
        )
        self.query_one("#sb-host", Static).update(
            "User   : " + getpass.getuser() + "\n"
            "OS     : " + platform.system() + " " + platform.release() + "\n"
            "Arch   : " + platform.machine() + "\n"
            "Python : " + platform.python_version() + "\n"
            "Cores  : " + str(os.cpu_count())
        )
        launcher = cfg.get("launcher", {})
        rows = []
        for name in launcher.get("sites", {}):
            rows.append("[" + C_BERRY_2 + "]🌐[/] " + escape(name))
        for name in launcher.get("apps", {}):
            rows.append("[" + C_LEAF + "]⚙[/] " + escape(name))
        rows.append("[" + C_DIM + "]/open <name> to launch[/]")
        self.query_one("#sb-launcher", Static).update("\n".join(rows))

    # ── Actions ──
    def action_api_manager(self) -> None:
        self.app.push_screen(APIManagerScreen(), lambda _r: self.refresh_status())

    def action_proxy_manager(self) -> None:
        self.app.push_screen(ProxyManagerScreen(), lambda _r: self.refresh_status())

    def action_model_picker(self) -> None:
        self.app.push_screen(ModelPickerScreen(), lambda _r: self.refresh_status())

    def action_settings(self) -> None:
        self.app.push_screen(SettingsScreen(), lambda _r: self.refresh_status())

    def action_toggle_sidebar(self) -> None:
        self.query_one("#sidebar").toggle_class("-active")

    def action_clear_log(self) -> None:
        self.query_one("#chat-log", VerticalScroll).remove_children()

    def action_new_chat(self) -> None:
        self.messages.clear()
        self.action_clear_log()
        self.log_info("New conversation started. Context cleared.")
        self.refresh_status()

    def action_export_chat(self) -> None:
        self.export_chat()

    def action_show_help(self) -> None:
        self.show_help()

    def action_about(self) -> None:
        self.app.push_screen(AboutScreen())

    def action_quit_app(self) -> None:
        self.app.exit()

    # ── Log helpers ──
    def log_info(self, text: str) -> None:
        self.chat_write("[" + C_BERRY_2 + "]◈[/] " + text)

    def log_error(self, text: str) -> None:
        self.chat_write(
            Panel(text, title="[bold " + C_ERR + "]✗ Error[/]", border_style=C_ERR, box=ROUNDED)
        )

    # ── Export ──
    def export_chat(self) -> None:
        if not self.messages:
            self.log_info("Nothing to export yet.")
            return
        cfg = self.app.cfg
        p = active_provider(cfg) or {}
        fname = datetime.now().strftime("elderberry_chat_%Y%m%d_%H%M%S.md")
        lines = [
            "# Elderberry Chat Export",
            "- Date: " + datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "- Provider: " + str(cfg.get("active_provider")) + " · Model: " + str(p.get("model")),
            "- Messages: " + str(len(self.messages)),
            "",
        ]
        for m in self.messages:
            who = "🧑 You" if m["role"] == "user" else "🍇 Elderberry"
            lines += ["## " + who, "", m["content"], ""]
        try:
            with open(fname, "w", encoding="utf-8") as f:
                f.write("\n".join(lines))
            self.log_info("Chat exported → [bold " + C_LEAF + "]" + fname + "[/]")
        except Exception as e:
            self.log_error("Export failed: " + escape(str(e)))

    # ── Help ──
    def show_help(self) -> None:
        t = Table(title="❖ ELDERBERRY — Commands & Keys", box=ROUNDED,
                  border_style=C_BERRY_4, title_style="bold " + C_BERRY_1)
        t.add_column("Command", style="bold " + C_BERRY_2, no_wrap=True)
        t.add_column("Description", style=C_TEXT)
        rows = [
            ("/help", "Show this help  (F1)"),
            ("/api", "Open API provider manager  (Ctrl+A)"),
            ("/proxy", "Open proxy manager  (Ctrl+P)"),
            ("/models", "Open model picker  (Ctrl+O)"),
            ("/settings", "System prompt, temperature, tokens…  (Ctrl+T)"),
            ("/use <provider>", "Quick-switch active provider"),
            ("/model <name>", "Quick-set model for active provider"),
            ("/temp <0..2>", "Set temperature"),
            ("/system <text>", "Set system prompt  (/system show · /system clear)"),
            ("/new", "New conversation, clear context  (Ctrl+N)"),
            ("/retry", "Regenerate the last answer"),
            ("/save", "Export chat to Markdown  (Ctrl+E)"),
            ("/sys", "Real system & connection info"),
            ("/open <name>", "Open a saved site or app"),
            ("/add site|app <name> <target>", "Save a site URL or app command"),
            ("/targets", "List saved sites & apps"),
            ("/about", "About & contact the developer  (F2)"),
            ("/version", "Show app version"),
            ("/clear", "Clear the screen  (Ctrl+L)"),
            ("↑ / ↓", "Browse your prompt history"),
        ]
        for c, d in rows:
            t.add_row(c, d)
        self.chat_write(t)

    # ── Prompt history (↑/↓) ──
    def on_key(self, event) -> None:
        try:
            inp = self.query_one("#user-input", Input)
        except Exception:
            return
        if not inp.has_focus or not self.prompt_history:
            return
        if event.key == "up":
            self.history_index = max(0, self.history_index - 1)
            inp.value = self.prompt_history[self.history_index]
            inp.cursor_position = len(inp.value)
            event.stop()
        elif event.key == "down":
            if self.history_index < len(self.prompt_history) - 1:
                self.history_index += 1
                inp.value = self.prompt_history[self.history_index]
            else:
                self.history_index = len(self.prompt_history)
                inp.value = ""
            inp.cursor_position = len(inp.value)
            event.stop()

    # ── Input ──
    def on_input_submitted(self, event: Input.Submitted) -> None:
        if event.input.id != "user-input":
            return
        text = event.input.value.strip()
        event.input.value = ""
        if not text:
            return
        self.prompt_history.append(text)
        self.history_index = len(self.prompt_history)
        if text.startswith("/"):
            self.handle_command(text)
        else:
            self.send_message(text)

    # ── Chat ──
    @work(exclusive=True)
    async def send_message(self, user_text) -> None:
        if self.is_busy:
            self.log_info("Still waiting for the previous answer…")
            return
        cfg = self.app.cfg
        if user_text is not None:
            self.chat_write(Panel(
                escape(user_text),
                title="[bold " + C_BERRY_2 + "]🧑 You[/]", title_align="right",
                border_style=C_BERRY_7, box=ROUNDED,
            ))
            self.messages.append({"role": "user", "content": user_text})

        window = int(cfg["settings"].get("history_window", 24))
        send_msgs = self.messages[-window:]

        indicator = self.query_one("#typing-indicator", Label)
        indicator.update(
            "◈ " + escape(cfg.get("active_provider", "")) + " is thinking … "
            "[" + C_DIM + "](" + ("proxy" if get_active_proxy(cfg) else "direct") + ")[/]"
        )
        indicator.add_class("-active")
        self.is_busy = True
        self.refresh_status()
        try:
            result = await asyncio.to_thread(call_ai, cfg, send_msgs)
        finally:
            self.is_busy = False
            indicator.remove_class("-active")

        if result.get("ok"):
            self.messages.append({"role": "assistant", "content": result["text"]})
            self.chat_write_ai(result)
        else:
            self.log_error(
                escape(str(result.get("error", "Unknown error")))
                + "\n\n[" + C_DIM + "]Tip: check your key (Ctrl+A), proxy (Ctrl+P) or /retry.[/]"
            )
        self.refresh_status()

    # ── Commands ──
    def handle_command(self, text: str) -> None:
        cfg = self.app.cfg
        parts = text.split()
        cmd = parts[0].lower()

        if cmd == "/help":
            self.show_help()

        elif cmd == "/api":
            self.action_api_manager()

        elif cmd == "/proxy":
            self.action_proxy_manager()

        elif cmd == "/settings":
            self.action_settings()

        elif cmd in ("/models", "/model") and len(parts) == 1:
            self.action_model_picker()

        elif cmd == "/model":
            p = active_provider(cfg)
            if not p:
                self.log_error("No active provider.")
                return
            model = " ".join(parts[1:])
            p["model"] = model
            if model not in p.get("models", []):
                p.setdefault("models", []).append(model)
            save_config(cfg)
            self.log_info("Model set → [bold]" + escape(model) + "[/]")
            self.refresh_status()

        elif cmd == "/use" and len(parts) > 1:
            name = " ".join(parts[1:])
            match = next((k for k in cfg["providers"] if k.lower() == name.lower()), None)
            if match:
                cfg["active_provider"] = match
                save_config(cfg)
                p = cfg["providers"][match]
                self.log_info("Switched → [bold]" + escape(match) + "[/] ("
                              + escape(p.get("model", "—")) + ")")
                self.refresh_status()
            else:
                self.log_error("Unknown provider. Available: "
                               + escape(", ".join(cfg["providers"])))

        elif cmd == "/temp" and len(parts) > 1:
            try:
                val = max(0.0, min(2.0, float(parts[1])))
                cfg["settings"]["temperature"] = val
                save_config(cfg)
                self.log_info("Temperature → [bold]" + str(val) + "[/]")
                self.refresh_status()
            except ValueError:
                self.log_error("Usage: /temp 0.7")

        elif cmd == "/system":
            rest = text.partition(" ")[2].strip()
            if not rest or rest.lower() == "show":
                self.log_info("System prompt: [italic]"
                              + escape(cfg["settings"].get("system_prompt", "") or "(empty)") + "[/]")
            elif rest.lower() == "clear":
                cfg["settings"]["system_prompt"] = ""
                save_config(cfg)
                self.log_info("System prompt cleared.")
            else:
                cfg["settings"]["system_prompt"] = rest
                save_config(cfg)
                self.log_info("System prompt updated.")

        elif cmd == "/new":
            self.action_new_chat()

        elif cmd == "/retry":
            while self.messages and self.messages[-1]["role"] == "assistant":
                self.messages.pop()
            if not self.messages:
                self.log_info("Nothing to retry yet.")
            else:
                self.send_message(None)

        elif cmd == "/save":
            self.export_chat()

        elif cmd == "/sys":
            p = active_provider(cfg) or {}
            proxy = get_active_proxy(cfg)
            self.chat_write(Panel(
                "[b]Time      :[/] " + datetime.now().strftime("%Y-%m-%d %H:%M:%S") + "\n"
                "[b]Host      :[/] " + platform.node() + " · " + platform.system() + " "
                + platform.release() + " · " + platform.machine() + "\n"
                "[b]Python    :[/] " + platform.python_version() + "\n"
                "[b]Provider  :[/] " + str(cfg.get("active_provider")) + " ("
                + p.get("type", "?") + ")\n"
                "[b]Endpoint  :[/] " + p.get("base_url", "—") + "\n"
                "[b]Model     :[/] " + p.get("model", "—") + "\n"
                "[b]Proxy     :[/] " + (proxy["url"] if proxy else "direct connection") + "\n"
                "[b]Config    :[/] " + os.path.abspath(CONFIG_FILE),
                title="⚙ System Info", border_style=C_BERRY_3, box=ROUNDED,
            ))

        elif cmd in ("/o", "/open") and len(parts) > 1:
            target = " ".join(parts[1:]).lower()
            launcher = cfg.get("launcher", {})
            sites = {k.lower(): v for k, v in launcher.get("sites", {}).items()}
            apps = {k.lower(): v for k, v in launcher.get("apps", {}).items()}
            if target in sites:
                self.log_info("Opening 🌐 [bold]" + escape(target) + "[/]")
                webbrowser.open(sites[target])
            elif target in apps:
                self.log_info("Launching ⚙ [bold]" + escape(target) + "[/]")
                try:
                    subprocess.Popen(apps[target], shell=True)
                except Exception as e:
                    self.log_error(str(e))
            else:
                self.log_error("Target '" + escape(target) + "' not found. See /targets.")

        elif cmd == "/add" and len(parts) >= 4 and parts[1].lower() in ("site", "app"):
            kind, name, value = parts[1].lower(), parts[2], " ".join(parts[3:])
            key = "sites" if kind == "site" else "apps"
            cfg.setdefault("launcher", {}).setdefault(key, {})[name] = value
            save_config(cfg)
            self.log_info("Saved " + kind + " [bold]" + escape(name) + "[/]")
            self.refresh_status()

        elif cmd == "/targets":
            launcher = cfg.get("launcher", {})
            t = Table(box=ROUNDED, border_style=C_BERRY_4)
            t.add_column("Type", style="bold " + C_BERRY_2)
            t.add_column("Name", style=C_TEXT)
            t.add_column("Target", style=C_DIM)
            for k, v in launcher.get("sites", {}).items():
                t.add_row("🌐 site", k, v)
            for k, v in launcher.get("apps", {}).items():
                t.add_row("⚙ app", k, v)
            self.chat_write(t)

        elif cmd in ("/about", "/developer", "/contact"):
            self.action_about()

        elif cmd == "/version":
            self.log_info("ELDERBERRY v" + APP_VERSION + " · build " + APP_BUILD)

        elif cmd == "/clear":
            self.action_clear_log()

        else:
            self.log_error("Unknown command: " + escape(cmd) + " — type /help.")


# ───────────────────── API MANAGER ─────────────────────

class APIManagerScreen(ModalScreen):
    """Add / edit / delete providers, set keys, endpoints and active provider."""

    BINDINGS = [("escape", "close_screen", "Close")]

    def action_close_screen(self) -> None:
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        with Vertical(classes="dialog"):
            yield Label("❖ API PROVIDER MANAGER", classes="dialog-title")
            yield Label(
                "Select a row to edit · ⭐ = active · type is 'gemini' or 'openai' "
                "(openai works for ChatGPT / OpenRouter / 9Router / any compatible server)",
                classes="dialog-hint",
            )
            yield DataTable(id="api-table")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Name  (e.g. Gemini)", id="f-name")
                yield Input(placeholder="Type: gemini | openai", id="f-type")
            yield Input(placeholder="Base URL  (e.g. https://api.openai.com/v1)", id="f-url")
            yield Input(placeholder="API Key", password=True, id="f-key")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Default model", id="f-model")
                yield Input(placeholder="Model list (comma separated)", id="f-models")
            with Horizontal(classes="btn-row"):
                yield Button("💾 Save", id="b-save", variant="success")
                yield Button("⭐ Set Active", id="b-active", variant="primary")
                yield Button("🔄 Fetch Models", id="b-fetch")
                yield Button("🗑 Delete", id="b-delete", variant="error")
                yield Button("✖ Close", id="b-close")
            yield Label("", id="api-status", classes="status-line")

    def on_mount(self) -> None:
        t = self.query_one("#api-table", DataTable)
        t.cursor_type = "row"
        t.add_columns(" ", "Name", "Type", "Model", "Endpoint", "Key")
        self.refresh_table()

    @property
    def cfg(self) -> dict:
        return self.app.cfg

    def refresh_table(self) -> None:
        t = self.query_one("#api-table", DataTable)
        t.clear()
        for name, p in self.cfg["providers"].items():
            marker = "⭐" if name == self.cfg.get("active_provider") else ""
            t.add_row(marker, name, p.get("type", ""), p.get("model", ""),
                      p.get("base_url", ""), mask_key(p.get("api_key", "")), key=name)

    def set_status(self, msg: str, ok: bool = True) -> None:
        color = C_OK if ok else C_ERR
        self.query_one("#api-status", Label).update("[" + color + "]" + escape(msg) + "[/]")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        name = event.row_key.value
        p = self.cfg["providers"].get(name)
        if not p:
            return
        self.query_one("#f-name", Input).value = name
        self.query_one("#f-type", Input).value = p.get("type", "openai")
        self.query_one("#f-url", Input).value = p.get("base_url", "")
        self.query_one("#f-key", Input).value = p.get("api_key", "")
        self.query_one("#f-model", Input).value = p.get("model", "")
        self.query_one("#f-models", Input).value = ", ".join(p.get("models", []))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "b-close":
            self.dismiss(None)
        elif bid == "b-save":
            self.save_provider()
        elif bid == "b-active":
            self.set_active()
        elif bid == "b-delete":
            self.delete_provider()
        elif bid == "b-fetch":
            self.fetch_models_worker()

    def save_provider(self) -> None:
        name = self.query_one("#f-name", Input).value.strip()
        ptype = self.query_one("#f-type", Input).value.strip().lower() or "openai"
        url = self.query_one("#f-url", Input).value.strip()
        key = self.query_one("#f-key", Input).value.strip()
        model = self.query_one("#f-model", Input).value.strip()
        models = [m.strip() for m in self.query_one("#f-models", Input).value.split(",") if m.strip()]
        if not name:
            self.set_status("Name is required.", ok=False)
            return
        if ptype not in ("gemini", "openai"):
            self.set_status("Type must be 'gemini' or 'openai'.", ok=False)
            return
        if not url:
            self.set_status("Base URL is required.", ok=False)
            return
        if model and model not in models:
            models.append(model)
        self.cfg["providers"][name] = {
            "type": ptype, "base_url": url, "api_key": key,
            "model": model or (models[0] if models else ""), "models": models,
        }
        if not self.cfg.get("active_provider"):
            self.cfg["active_provider"] = name
        save_config(self.cfg)
        self.refresh_table()
        self.set_status("Provider '" + name + "' saved.")

    def set_active(self) -> None:
        name = self.query_one("#f-name", Input).value.strip()
        if name not in self.cfg["providers"]:
            self.set_status("Select a provider first (click its row).", ok=False)
            return
        self.cfg["active_provider"] = name
        save_config(self.cfg)
        self.refresh_table()
        self.set_status("'" + name + "' is now the active provider.")

    def delete_provider(self) -> None:
        name = self.query_one("#f-name", Input).value.strip()
        if name not in self.cfg["providers"]:
            self.set_status("Select a provider first (click its row).", ok=False)
            return
        del self.cfg["providers"][name]
        if self.cfg.get("active_provider") == name:
            remaining = list(self.cfg["providers"])
            self.cfg["active_provider"] = remaining[0] if remaining else ""
        save_config(self.cfg)
        self.refresh_table()
        self.set_status("Provider '" + name + "' deleted.")

    @work(exclusive=True)
    async def fetch_models_worker(self) -> None:
        name = self.query_one("#f-name", Input).value.strip()
        if name not in self.cfg["providers"]:
            self.set_status("Select a saved provider first, then fetch.", ok=False)
            return
        self.set_status("Fetching live model list for '" + name + "'…")
        ok, result = await asyncio.to_thread(fetch_models, self.cfg, name)
        if ok:
            p = self.cfg["providers"][name]
            p["models"] = result
            if p.get("model") not in result and result:
                p["model"] = result[0]
            save_config(self.cfg)
            self.query_one("#f-models", Input).value = ", ".join(result)
            self.query_one("#f-model", Input).value = p.get("model", "")
            self.refresh_table()
            self.set_status(str(len(result)) + " models fetched for '" + name + "'.")
        else:
            self.set_status("Fetch failed: " + str(result), ok=False)


# ───────────────────── MODEL PICKER ─────────────────────

class ModelPickerScreen(ModalScreen):
    """Pick the model for the active provider, or fetch the live list."""

    BINDINGS = [("escape", "close_screen", "Close")]

    def action_close_screen(self) -> None:
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        with Vertical(classes="dialog"):
            yield Label("❖ MODEL PICKER", id="model-title", classes="dialog-title")
            yield Label("Click a row to activate that model · ● = current",
                        classes="dialog-hint")
            yield DataTable(id="model-table")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Custom model name…", id="f-custom-model")
            with Horizontal(classes="btn-row"):
                yield Button("✓ Use Custom", id="b-use-custom", variant="primary")
                yield Button("🔄 Fetch From API", id="b-refresh")
                yield Button("✖ Close", id="b-close")
            yield Label("", id="model-status", classes="status-line")

    def on_mount(self) -> None:
        t = self.query_one("#model-table", DataTable)
        t.cursor_type = "row"
        t.add_columns(" ", "Model")
        name = self.app.cfg.get("active_provider", "—")
        self.query_one("#model-title", Label).update("❖ MODEL PICKER — " + name)
        self.refresh_table()

    @property
    def cfg(self) -> dict:
        return self.app.cfg

    def refresh_table(self) -> None:
        t = self.query_one("#model-table", DataTable)
        t.clear()
        p = active_provider(self.cfg)
        if not p:
            return
        current = p.get("model", "")
        for m in p.get("models", []):
            t.add_row("●" if m == current else "", m, key=m)

    def set_status(self, msg: str, ok: bool = True) -> None:
        color = C_OK if ok else C_ERR
        self.query_one("#model-status", Label).update("[" + color + "]" + escape(msg) + "[/]")

    def _set_model(self, model: str) -> None:
        p = active_provider(self.cfg)
        if not p or not model:
            return
        p["model"] = model
        if model not in p.get("models", []):
            p.setdefault("models", []).append(model)
        save_config(self.cfg)
        self.refresh_table()
        self.set_status("Model set → " + model)

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        self._set_model(event.row_key.value)

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        if bid == "b-close":
            self.dismiss(None)
        elif bid == "b-use-custom":
            self._set_model(self.query_one("#f-custom-model", Input).value.strip())
        elif bid == "b-refresh":
            self.refresh_worker()

    @work(exclusive=True)
    async def refresh_worker(self) -> None:
        name = self.cfg.get("active_provider", "")
        self.set_status("Fetching live model list…")
        ok, result = await asyncio.to_thread(fetch_models, self.cfg, name)
        if ok:
            p = self.cfg["providers"][name]
            p["models"] = result
            if p.get("model") not in result and result:
                p["model"] = result[0]
            save_config(self.cfg)
            self.refresh_table()
            self.set_status(str(len(result)) + " models available.")
        else:
            self.set_status("Fetch failed: " + str(result), ok=False)


# ───────────────────── PROXY MANAGER ─────────────────────

class ProxyManagerScreen(ModalScreen):
    """Add / test / toggle proxies, and switch the global tunnel on or off."""

    BINDINGS = [("escape", "close_screen", "Close")]

    def action_close_screen(self) -> None:
        self.dismiss(None)

    def __init__(self) -> None:
        super().__init__()
        self.ping_results = {}

    def compose(self) -> ComposeResult:
        with Vertical(classes="dialog"):
            yield Label("❖ PROXY MANAGER", classes="dialog-title")
            yield Label(
                "Select a row to edit · ⭐ = active route · Test sends a real request "
                "through the proxy and measures latency",
                classes="dialog-hint",
            )
            yield DataTable(id="proxy-table")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Name  (e.g. Local Tunnel)", id="f-pname")
                yield Input(placeholder="URL  (e.g. http://127.0.0.1:2080 or socks5://…)", id="f-purl")
            with Horizontal(classes="btn-row"):
                yield Button("💾 Save", id="b-psave", variant="success")
                yield Button("⭐ Set Active", id="b-pactive", variant="primary")
                yield Button("📡 Test", id="b-ptest")
                yield Button("⎻ On/Off", id="b-ptoggle")
                yield Button("", id="b-master", variant="warning")
                yield Button("🗑 Delete", id="b-pdelete", variant="error")
                yield Button("✖ Close", id="b-pclose")
            yield Label("", id="proxy-status", classes="status-line")

    def on_mount(self) -> None:
        t = self.query_one("#proxy-table", DataTable)
        t.cursor_type = "row"
        t.add_columns(" ", "Name", "URL", "State", "Ping")
        self.refresh_table()

    @property
    def cfg(self) -> dict:
        return self.app.cfg

    def refresh_table(self) -> None:
        t = self.query_one("#proxy-table", DataTable)
        t.clear()
        for name, p in self.cfg["proxies"].items():
            marker = "⭐" if name == self.cfg.get("active_proxy") else ""
            state = "on" if p.get("enabled", True) else "off"
            t.add_row(marker, name, p.get("url", ""), state,
                      self.ping_results.get(name, "—"), key=name)
        master = self.query_one("#b-master", Button)
        master.label = ("🌐 Tunnel: ON" if self.cfg.get("proxy_enabled", False)
                        else "🌐 Tunnel: OFF (direct)")

    def set_status(self, msg: str, ok: bool = True) -> None:
        color = C_OK if ok else C_ERR
        self.query_one("#proxy-status", Label).update("[" + color + "]" + escape(msg) + "[/]")

    def on_data_table_row_selected(self, event: DataTable.RowSelected) -> None:
        name = event.row_key.value
        p = self.cfg["proxies"].get(name)
        if not p:
            return
        self.query_one("#f-pname", Input).value = name
        self.query_one("#f-purl", Input).value = p.get("url", "")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        name = self.query_one("#f-pname", Input).value.strip()
        if bid == "b-pclose":
            self.dismiss(None)
        elif bid == "b-master":
            self.cfg["proxy_enabled"] = not self.cfg.get("proxy_enabled", False)
            save_config(self.cfg)
            self.refresh_table()
            self.set_status("Tunnel is now "
                            + ("ON." if self.cfg["proxy_enabled"] else "OFF — direct connection."))
        elif bid == "b-psave":
            url = self.query_one("#f-purl", Input).value.strip()
            if not name or not url:
                self.set_status("Name and URL are both required.", ok=False)
                return
            existing = self.cfg["proxies"].get(name, {})
            self.cfg["proxies"][name] = {"url": url, "enabled": existing.get("enabled", True)}
            if not self.cfg.get("active_proxy"):
                self.cfg["active_proxy"] = name
            save_config(self.cfg)
            self.refresh_table()
            self.set_status("Proxy '" + name + "' saved.")
        elif bid == "b-pactive":
            if name not in self.cfg["proxies"]:
                self.set_status("Select a proxy first (click its row).", ok=False)
                return
            self.cfg["active_proxy"] = name
            self.cfg["proxy_enabled"] = True
            save_config(self.cfg)
            self.refresh_table()
            self.set_status("Active route → '" + name + "' (tunnel ON).")
        elif bid == "b-ptoggle":
            if name not in self.cfg["proxies"]:
                self.set_status("Select a proxy first (click its row).", ok=False)
                return
            p = self.cfg["proxies"][name]
            p["enabled"] = not p.get("enabled", True)
            save_config(self.cfg)
            self.refresh_table()
            self.set_status("'" + name + "' → " + ("enabled." if p["enabled"] else "disabled."))
        elif bid == "b-pdelete":
            if name not in self.cfg["proxies"]:
                self.set_status("Select a proxy first (click its row).", ok=False)
                return
            del self.cfg["proxies"][name]
            if self.cfg.get("active_proxy") == name:
                remaining = list(self.cfg["proxies"])
                self.cfg["active_proxy"] = remaining[0] if remaining else ""
            save_config(self.cfg)
            self.refresh_table()
            self.set_status("Proxy '" + name + "' deleted.")
        elif bid == "b-ptest":
            self.test_worker(name)

    @work(exclusive=True)
    async def test_worker(self, name: str) -> None:
        if name not in self.cfg["proxies"]:
            self.set_status("Select a proxy first (click its row).", ok=False)
            return
        self.set_status("Testing '" + name + "' — sending request through the proxy…")
        ok, msg = await asyncio.to_thread(test_proxy, self.cfg["proxies"][name]["url"])
        self.ping_results[name] = msg if ok else "failed"
        self.refresh_table()
        if ok:
            self.set_status("'" + name + "' is alive · latency " + msg + ".")
        else:
            self.set_status("'" + name + "' failed: " + msg, ok=False)


# ───────────────────── SETTINGS ─────────────────────

class SettingsScreen(ModalScreen):
    """System prompt and generation settings."""

    BINDINGS = [("escape", "close_screen", "Close")]

    def action_close_screen(self) -> None:
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        with Vertical(classes="dialog"):
            yield Label("❖ SETTINGS", classes="dialog-title")
            yield Label("Persona / system prompt:", classes="dialog-hint")
            yield Input(placeholder="System prompt…", id="s-system")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Temperature (0..2)", id="s-temp")
                yield Input(placeholder="Max tokens", id="s-maxtok")
            with Horizontal(classes="form-row"):
                yield Input(placeholder="Request timeout (s)", id="s-timeout")
                yield Input(placeholder="History window (messages)", id="s-window")
            with Horizontal(classes="btn-row"):
                yield Button("💾 Save", id="b-ssave", variant="success")
                yield Button("✖ Close", id="b-sclose")
            yield Label("", id="s-status", classes="status-line")

    def on_mount(self) -> None:
        s = self.app.cfg["settings"]
        self.query_one("#s-system", Input).value = str(s.get("system_prompt", ""))
        self.query_one("#s-temp", Input).value = str(s.get("temperature", 0.7))
        self.query_one("#s-maxtok", Input).value = str(s.get("max_tokens", 4096))
        self.query_one("#s-timeout", Input).value = str(s.get("timeout", 60))
        self.query_one("#s-window", Input).value = str(s.get("history_window", 24))

    def on_button_pressed(self, event: Button.Pressed) -> None:
        if event.button.id == "b-sclose":
            self.dismiss(None)
            return
        if event.button.id != "b-ssave":
            return
        s = self.app.cfg["settings"]
        status = self.query_one("#s-status", Label)
        try:
            s["system_prompt"] = self.query_one("#s-system", Input).value.strip()
            s["temperature"] = max(0.0, min(2.0, float(self.query_one("#s-temp", Input).value or 0.7)))
            s["max_tokens"] = max(1, int(self.query_one("#s-maxtok", Input).value or 4096))
            s["timeout"] = max(5, int(self.query_one("#s-timeout", Input).value or 60))
            s["history_window"] = max(2, int(self.query_one("#s-window", Input).value or 24))
            save_config(self.app.cfg)
            status.update("[" + C_OK + "]Settings saved.[/]")
        except ValueError:
            status.update("[" + C_ERR + "]Invalid number in one of the fields.[/]")


# ───────────────────── APP ─────────────────────

# ───────────────────── ABOUT & CONTACT ─────────────────────

def about_art() -> str:
    rows = []
    for text, color in BERRY_ART[3:10]:
        rows.append("[bold " + color + "]" + text + "[/]")
    return "\n".join(rows)


def about_text() -> str:
    return (
        "[bold " + C_BERRY_1 + "]ELDERBERRY[/] [" + C_DIM + "]· Terminal AI Super-Client[/]\n"
        "[b]Version  :[/] v" + APP_VERSION + "   [" + C_DIM + "]build " + APP_BUILD + "[/]\n"
        "[b]Engine   :[/] Python " + platform.python_version() + " · Textual UI\n"
        "\n"
        "[bold " + C_BERRY_2 + "]── Developer ──[/]\n"
        "[b]Name     :[/] " + DEV_NAME + "   [" + C_DIM + "]" + DEV_HANDLE + "[/]\n"
        "[b]Email    :[/] " + DEV_EMAIL + "\n"
        "[b]GitHub   :[/] " + DEV_GITHUB + "\n"
        "[b]Telegram :[/] " + DEV_TELEGRAM + "\n"
        "\n"
        "[" + C_DIM + "]Made with 🍇 — feedback & stars are always welcome![/]"
    )


class AboutScreen(ModalScreen):
    """About the app + contact the developer."""

    BINDINGS = [("escape", "close_screen", "Close")]

    def action_close_screen(self) -> None:
        self.dismiss(None)

    def compose(self) -> ComposeResult:
        with Vertical(classes="dialog"):
            yield Label("❖ ABOUT & CONTACT", classes="dialog-title")
            yield Static(about_art(), id="about-art")
            yield Static(about_text(), id="about-text")
            with Horizontal(classes="btn-row"):
                yield Button("🐙 GitHub", id="b-github", variant="primary")
                yield Button("✈ Telegram", id="b-telegram")
                yield Button("✉ Email", id="b-email")
                yield Button("✖ Close", id="b-aclose")
            yield Label("", id="about-status", classes="status-line")

    def on_button_pressed(self, event: Button.Pressed) -> None:
        bid = event.button.id
        status = self.query_one("#about-status", Label)
        if bid == "b-aclose":
            self.dismiss(None)
        elif bid == "b-github":
            webbrowser.open(DEV_GITHUB)
            status.update("[" + C_OK + "]Opening GitHub…[/]")
        elif bid == "b-telegram":
            webbrowser.open(DEV_TELEGRAM)
            status.update("[" + C_OK + "]Opening Telegram…[/]")
        elif bid == "b-email":
            webbrowser.open("mailto:" + DEV_EMAIL + "?subject=ELDERBERRY%20v" + APP_VERSION)
            status.update("[" + C_OK + "]Opening mail client…[/]")


class ElderberryApp(App):
    CSS = CSS
    TITLE = "ELDERBERRY"
    SUB_TITLE = "AI Super-Client v" + APP_VERSION
    # Keep Textual's command palette off Ctrl+P so it never shadows the proxy manager.
    COMMAND_PALETTE_BINDING = "f3"

    def __init__(self) -> None:
        super().__init__()
        self.cfg = load_config()

    def on_mount(self) -> None:
        self.push_screen(SplashScreen())


if __name__ == "__main__":
    ElderberryApp().run()
