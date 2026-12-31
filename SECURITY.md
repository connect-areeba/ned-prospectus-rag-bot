# Security Policy

## Scope & Unofficial Status

The **NED AI Admission Assistant** is an unofficial, student-built open-source assistant grounded in the public **NED Undergraduate Prospectus 2025**. It does not connect to any NED University internal database, student portal, or payment system.

## Built-In Security Controls

- **API Key Protection**: Keys are loaded strictly from environment variables / `.env` via `pydantic.SecretStr` and masked in `repr()` and log output (`src/ned_assistant/logging_utils.py`).
- **Prompt-Injection Defense**: Incoming queries are screened for instruction-override, roleplay/jailbreak, and system-tag smuggling patterns (`src/ned_assistant/security/guardrails.py`), and `systemprompt.txt` enforces strict data-vs-instruction boundaries.
- **PII Protection**: Queries containing Pakistani CNIC patterns (`XXXXX-XXXXXXX-X`), payment card numbers, or password literals are blocked before reaching the LLM and redacted from logs.
- **XSS Prevention**: All retrieved prospectus excerpts and section titles rendered in HTML citation cards are escaped with `html.escape`.
- **Rate Limiting & Outage Isolation**: Per-session sliding-window rate limiting (`SlidingWindowRateLimiter`) and a `CircuitBreaker` protect upstream API quotas and degrade gracefully to verified prospectus excerpts.
- **Web Server Hardening**: `.streamlit/config.toml` enforces `enableCORS = true` and `enableXsrfProtection = true`; `Dockerfile` runs as a non-root user (`appuser`).

## Reporting a Vulnerability

If you discover a security issue (such as a secret leak, prompt-injection bypass, or XSS vector), please do not open a public issue with exploit details. Instead, contact the repository maintainer privately via GitHub Security Advisories on `connect-areeba/ned-prospectus-rag-bot`.
