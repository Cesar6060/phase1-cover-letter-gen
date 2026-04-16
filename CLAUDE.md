# Phase 1 — Cover Letter Generator

## What this is

Phase 1 of a 9-phase AI engineering learning journey. Demonstrates prompt engineering
fundamentals: structured prompts, JSON-structured output, retry with exponential backoff,
token and cost tracking, and shipping an LLM feature with a usable interface.

## Current state

- CLI entrypoint: main.py (working)
- Core logic: llm.py — generate_cover_letter returns a CoverLetterResult dataclass
- System prompt: prompts.py
- File parsing: read_file() in main.py handles .txt, .pdf, .docx
- Next step: add Streamlit UI in streamlit_app.py

## Commands

- python3 -m pip install -r requirements.txt
- python3 main.py --job <path> --resume <path>
- streamlit run streamlit_app.py
- ruff check . && ruff format .

## Architecture

- Python 3, venv-based virtualenv
- Anthropic Claude (claude-sonnet-4-20250514) for generation
- No database, no deployment — local only
- Multi-format input: .txt, .pdf (pdfplumber), .docx (python-docx)
- Core AI logic lives in llm.py; main.py and streamlit_app.py are thin wrappers

## Conventions

- Type hints on every function signature
- generate_cover_letter returns a CoverLetterResult dataclass (content + metadata)
- Every LLM interaction tracks: model, input_tokens, output_tokens, cost_usd, attempts
- Never log or print the full resume or job description — privacy
- .env holds ANTHROPIC_API_KEY — never commit

## Watch Out

- json.loads on the model response is fragile — any preamble or code fence breaks it.
  Known limitation, migrating to Anthropic tool use in v2.
- Bare `except Exception` in generate_cover_letter catches everything equally — should
  split by error type (rate limit vs parse error) in v2.
- Model name is hardcoded as a module-level constant (MODEL). Config variable in v2.
- Pricing constants (COST_PER_INPUT_TOKEN, COST_PER_OUTPUT_TOKEN) must be updated
  manually when Anthropic pricing changes.
- PDFs with only images (scanned) return empty text — no OCR fallback.

## Design Decisions I Need to Defend

- Why Claude over GPT-4: stronger structured output, better long-context for resumes,
  better writing tone for cover letters.
- Why JSON parsing instead of tool use right now: shipped functional first, migrating
  to tool use in v2 for guaranteed schema compliance.
- Why exponential backoff with 3 retries: handles transient 429s without over-spending
  on deterministic parse errors (known imperfect — v2 splits error types).
- Why Streamlit for the UI: stays in Python, ships in hours, recognized in AI/ML hiring
  contexts, doesn't distract from AI engineering focus.
- Why a dataclass for the return value: type safety, IDE autocomplete, easier to extend
  than a raw dict.

## Streamlit UI Plan

- Rich display: email subject as page header, matched_skills as colored badges,
  cover letter in a copyable code block.
- Sidebar: project purpose, tech stack, the 5 design decisions above.
- After generation, caption shows: model, tokens in/out, cost, attempts.
- File upload for resume (.txt/.pdf/.docx); textarea for job description.
- Dark theme via .streamlit/config.toml.
