# Changelog

All notable changes to Elderberry are documented here.
This project follows [Semantic Versioning](https://semver.org/).

---

## [2.1.0] — build 2026.07.04

### Added
- **Pro Proxy Manager** (<kbd>Ctrl</kbd>+<kbd>P</kbd>) — unlimited named tunnels, real latency benchmarking against `generate_204`, per-proxy and global toggles.
- **Live model discovery** (<kbd>Ctrl</kbd>+<kbd>O</kbd>) — queries the provider's real `/models` endpoint; Gemini results are filtered by `supportedGenerationMethods`.
- **Dual-strategy clipboard** — OSC-52 escape plus OS-native fallback (`clip` / `pbcopy` / `wl-copy` / `xclip` / `xsel`).
- **Per-code-block copy buttons** on every AI reply, in addition to "Copy reply".
- **Built-in launcher** — `/add site`, `/add app`, `/open`, `/targets`.
- **Live telemetry sidebar** — SESSION, HOST and LAUNCHER panels (<kbd>Ctrl</kbd>+<kbd>B</kbd>).
- **Settings modal** (<kbd>Ctrl</kbd>+<kbd>T</kbd>) — system prompt, temperature, max tokens, timeout, history window.
- **Markdown export** of the full transcript (<kbd>Ctrl</kbd>+<kbd>E</kbd> / `/save`).
- **About screen** (<kbd>F2</kbd>) with clickable GitHub / Telegram / Email actions.
- **Animated splash screen** with 12-row gradient elderberry ASCII art.
- **Prompt history** navigation with <kbd>↑</kbd> / <kbd>↓</kbd>.
- `/retry` to regenerate the last answer.
- Windows EXE build pipeline — `build_exe.bat`, `elderberry.ico`, embedded `version_info.txt` metadata.

### Changed
- Textual's command palette moved from <kbd>Ctrl</kbd>+<kbd>P</kbd> to <kbd>F3</kbd> so the Proxy Manager owns that shortcut.
- Provider credentials now default to environment variables (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`) instead of being embedded in the source.
- Config loading deep-merges shipped defaults, so upgrading never breaks an existing `elderberry_config.json`.

### Security
- Removed a hardcoded API key from `DEFAULT_CONFIG`.
- API keys are masked throughout the UI (`AQ.Ab…CL-g`).
- Disabling the proxy now installs an empty `ProxyHandler`, preventing ambient `HTTP_PROXY` environment variables from hijacking requests.

---

## [2.0.0]

### Added
- Multi-provider architecture with two protocol adapters: native Gemini `generateContent` and OpenAI-compatible `/chat/completions`.
- API Manager (<kbd>Ctrl</kbd>+<kbd>A</kbd>) for provider CRUD.
- Markdown-rendered replies with syntax-highlighted code blocks.
- Per-reply telemetry: model name, wall-clock latency, real token counts.

---

## [1.0.0]

- Initial release — single-provider terminal chat client built on Textual.
