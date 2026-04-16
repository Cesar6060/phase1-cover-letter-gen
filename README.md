# Phase 1 — Cover Letter Generator

> Part of a [9-phase AI engineering learning journey](#the-journey). This is project 1/9.

An LLM-powered cover letter generator that takes your resume and a job description and produces a tailored cover letter with matched skills and a suggested email subject line. Ships with both a CLI and a clean Streamlit UI.

## Demo

![Streamlit UI screenshot](docs/screenshot.png)

## What it does

- Upload your resume (`.txt`, `.pdf`, or `.docx`) and paste a job description
- The system extracts text from any file format, builds a structured prompt, and calls Anthropic's Claude API
- You get back: a suggested email subject line, the skills from your resume that match the job, and a tailored cover letter
- Every generation displays the model used, tokens consumed, API cost, and retry attempts — so the AI engineering is visible, not hidden

## Quick start

```bash
# Clone and enter the project
git clone https://github.com/Cesar6060/phase1-cover-letter-gen.git
cd phase1-cover-letter-gen

# Set up a virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
python3 -m pip install -r requirements.txt

# Set your Anthropic API key
echo "ANTHROPIC_API_KEY=sk-ant-your-key-here" > .env

# Run the UI
streamlit run streamlit_app.py

# Or run the CLI
python3 main.py --job path/to/job.txt --resume path/to/resume.pdf
```

Get an Anthropic API key at [console.anthropic.com](https://console.anthropic.com).

## Tech stack

- **Python 3** — core language
- **Anthropic Claude (Sonnet 4)** — generation with JSON-structured output
- **Streamlit** — the UI; stays in Python, ships fast
- **pdfplumber** — PDF text extraction
- **python-docx** — Word document text extraction
- **python-dotenv** — environment variable loading

## What I learned

This project focused on prompt engineering fundamentals:

- **Structured output via JSON** — the system prompt instructs Claude to return JSON with specific fields (`email_subject`, `matched_skills`, `cover_letter`), which the client parses into a typed dataclass.
- **Retry logic with exponential backoff** — transient API errors (429 rate limits, network hiccups) are retried with 1s/2s/4s delays.
- **Token and cost tracking** — every API call captures input/output tokens and computes USD cost from current Anthropic pricing. Surfaced in the UI so users see the economics.
- **Clean separation of concerns** — AI logic in `llm.py`, CLI in `main.py`, UI in `streamlit_app.py`. Core logic imported into both entrypoints, never duplicated.
- **Multi-format input handling** — one `read_file()` function dispatches to the right parser based on extension.

## Design decisions

- **Claude over GPT-4** for stronger structured output, better writing tone, and larger context for long resumes.
- **JSON parsing now, tool use in v2** — shipped functional first; migrating to Anthropic tool use for guaranteed schema compliance is the first improvement on the list.
- **Streamlit over a custom frontend** — this is an AI engineering portfolio piece, not a frontend one. Streamlit lets the Python skill show through without a detour into JavaScript.
- **Dataclass return type** over raw dict — type safety, IDE autocomplete, and easier to extend than a dict of loose keys.

## Known limitations (v2 targets)

- **Fragile JSON parsing.** `json.loads` fails on any preamble or markdown fences the model might include. The retry loop masks it but wastes API calls on deterministic errors. Fix: migrate to Anthropic tool use with a strict schema.
- **Overly broad exception handling.** `except Exception` catches everything equally — rate limits and parse errors deserve different responses. Fix: split by error type.
- **Hardcoded model.** The model name is a module-level constant. Fix: move to config so swapping for evaluation is a one-line change.
- **No OCR fallback.** Scanned PDFs (images with no embedded text) return empty strings. The UI catches and reports this, but no text recovery is attempted.

## The journey

This is phase 1 of a 9-phase AI engineering curriculum I'm working through:

1. **LLM Fundamentals & Prompt Engineering** ← you are here
2. Embeddings & Vector Databases
3. RAG Pipelines with LangChain
4. Fine-Tuning with Hugging Face (LoRA/QLoRA)
5. AI Agents & Tool Use
6. Multi-Agent Systems & MCP
7. Production APIs with FastAPI
8. MLOps, Evaluation & Monitoring
9. Capstone

## License

MIT — do what you want with it.
