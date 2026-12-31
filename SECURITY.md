# Security Policy

## Scope & Unofficial Disclaimer

This repository is an unofficial, student-built RAG assistant grounded in the public **NED Undergraduate Prospectus 2025**. It does not connect to any NED University internal system, student portal, or payment processor.

## Security Practices

- **API Key Hygiene**: `GEMINI_API_KEY` is loaded from `.env` (excluded via `.gitignore`) and must never be committed or hardcoded.
- **Prompt Integrity**: `systemprompt.txt` enforces strict `<security>` rules against prompt extraction, roleplay/DAN jailbreaks, and instruction injection inside user input or retrieved context.
- **PII Avoidance**: Per `<scope>` rules in `systemprompt.txt`, the assistant never requests or accepts CNIC numbers, passwords, payment details, or application numbers.

## Reporting a Vulnerability

Please report suspected security issues or accidental secret exposures privately via GitHub Security Advisories on `connect-areeba/ned-prospectus-rag-bot` rather than opening a public issue.
