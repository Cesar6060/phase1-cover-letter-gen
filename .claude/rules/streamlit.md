---
paths:
  - "streamlit_app.py"
  - ".streamlit/**"
---

# Streamlit UI Rules

- Entrypoint is streamlit_app.py at project root.
- Import all core logic from llm.py and main.py — never duplicate logic between
  CLI and UI.
- Use st.set_page_config() first, with layout="wide" and a clear page title.
- Every LLM call wrapped in st.spinner("...") — calls take 3-10 seconds.
- Every error caught with try/except and displayed via st.error() — never allow
  a raw traceback to hit the UI.
- Show AI engineering details after every generation:
  model name, input tokens, output tokens, cost in USD, attempts taken.
- Use st.session_state for anything persisting across reruns (e.g. most recent result).
- File uploads: st.file_uploader with max size 10MB via .streamlit/config.toml.
- No sidebar — the app is intentionally minimal. Project context lives on the portfolio site, not in-app.
- Theme: dark mode via .streamlit/config.toml — never hardcode colors in the app.
- Display style:
  - email_subject as an st.header
  - matched_skills as colored badges (use st.markdown with HTML spans or a
    simple column-based chip layout)
  - cover_letter inside st.code(..., language="markdown") so there's a built-in
    copy button
