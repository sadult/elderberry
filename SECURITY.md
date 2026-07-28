# Security Policy

## Supported versions

| Version | Supported |
|---|---|
| 2.1.x | ✅ |
| < 2.1 | ❌ |

## Reporting a vulnerability

Please **do not open a public issue** for security problems.

Email **themersad@gmail.com** with:

- a description of the issue,
- steps to reproduce,
- affected version,
- potential impact.

You can expect an initial response within a few days.

## Handling API keys

Elderberry stores provider credentials in `elderberry_config.json` **in plain text**, next to the script.

- `elderberry_config.json` is listed in `.gitignore` — never commit it.
- Prefer environment variables (`GEMINI_API_KEY`, `OPENAI_API_KEY`, `OPENROUTER_API_KEY`), which are read as defaults.
- Keys are masked in the UI (`AQ.Ab…CL-g`), so screenshots are safe by default.
- If a key is ever exposed, **revoke and rotate it immediately** in your provider's console.

## Network behaviour

Elderberry has **no telemetry, no analytics, and no update checks**. It contacts only:

1. the API endpoints you configure,
2. `https://www.gstatic.com/generate_204` — used solely to benchmark proxy latency when you press **Test**.

When the proxy is disabled, an empty `ProxyHandler` is installed so ambient `HTTP_PROXY` / `HTTPS_PROXY` environment variables cannot silently redirect your traffic.
