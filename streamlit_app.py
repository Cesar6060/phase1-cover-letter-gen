import streamlit as st
import pdfplumber
import tempfile
import anthropic
from docx import Document
from streamlit.runtime.uploaded_file_manager import UploadedFile

import llm


st.set_page_config(
    page_title="Cover Letter Generator",
    page_icon="📝",
    layout="wide",
)

# CSS to wrap text in code blocks
st.markdown(
    """
    <style>
    code {
        white-space: pre-wrap !important;
        word-wrap: break-word !important;
    }
    </style>
    """,
    unsafe_allow_html=True,
)


def read_uploaded_file(uploaded_file: UploadedFile) -> str:
    """Read text content from an uploaded file (.txt, .pdf, .docx)."""
    name = uploaded_file.name.lower()

    if name.endswith(".txt"):
        return uploaded_file.read().decode("utf-8")

    elif name.endswith(".pdf"):
        text = ""
        with pdfplumber.open(uploaded_file) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text

    elif name.endswith(".docx"):
        with tempfile.NamedTemporaryFile(delete=False, suffix=".docx") as tmp:
            tmp.write(uploaded_file.read())
            tmp.flush()
            doc = Document(tmp.name)
            return "\n".join([p.text for p in doc.paragraphs])

    else:
        raise ValueError(f"Unsupported file type: {uploaded_file.name}")


# --- Main Area ---
st.header("Generate a Cover Letter")

col1, col2 = st.columns(2)

with col1:
    st.subheader("Resume")
    resume_file = st.file_uploader(
        "Upload your resume",
        type=["txt", "pdf", "docx"],
        help="Supported formats: .txt, .pdf, .docx (max 10MB)",
    )

with col2:
    st.subheader("Job Description")
    job_description = st.text_area(
        "Paste the job description",
        height=200,
        placeholder="Paste the full job description here...",
    )

# --- Generate Button ---
generate_clicked = st.button("Generate Cover Letter", type="primary", use_container_width=True)

if generate_clicked:
    # Validate inputs
    if not resume_file:
        st.warning("Please upload your resume.")
    elif not job_description.strip():
        st.warning("Please paste the job description.")
    else:
        # Parse resume
        try:
            resume_text = read_uploaded_file(resume_file)
        except ValueError as e:
            st.error(str(e))
            st.stop()

        if not resume_text.strip():
            st.error(
                "Resume appears empty or scanned (image-only PDF). "
                "Please use a text-based PDF or paste your resume as a .txt file."
            )
            st.stop()

        # Generate cover letter
        with st.spinner("Generating your cover letter..."):
            try:
                result = llm.generate_cover_letter(job_description, resume_text)
                st.session_state["result"] = result
            except anthropic.APIError as e:
                st.error(f"API error: {e.message}")
                st.stop()
            except Exception as e:
                st.error(
                    "Failed to generate cover letter. The model returned invalid output. "
                    "Please try again."
                )
                st.stop()

# --- Display Result ---
if "result" in st.session_state:
    result = st.session_state["result"]

    st.markdown("---")
    st.header(result.email_subject)

    # Matched skills as badges
    if result.matched_skills:
        badges_html = " ".join(
            f'<span style="background-color: #2e7d32; color: white; '
            f'padding: 4px 12px; border-radius: 16px; margin-right: 8px; '
            f'font-size: 14px;">{skill}</span>'
            for skill in result.matched_skills
        )
        st.markdown(f"**Matched Skills:** {badges_html}", unsafe_allow_html=True)

    st.markdown("")
    st.code(result.cover_letter, language="markdown")

    # Generation metadata
    cost_cents = result.cost_usd * 100
    st.caption(
        f"**Model:** {result.model} · "
        f"**Tokens:** {result.input_tokens:,} in / {result.output_tokens:,} out · "
        f"**Cost:** {cost_cents:.1f}¢ · "
        f"**Attempts:** {result.attempts}"
    )
