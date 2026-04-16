import llm
import argparse
import pdfplumber
from docx import Document


def read_file(filepath):
    if filepath.endswith(".txt"):
        with open(filepath, "r") as f:
            return f.read()

    elif filepath.endswith(".pdf"):
        text = ""
        with pdfplumber.open(filepath) as pdf:
            for page in pdf.pages:
                text += page.extract_text() or ""
        return text

    elif filepath.endswith(".docx"):
        doc = Document(filepath)
        return "\n".join([p.text for p in doc.paragraphs])

    else:
        raise ValueError(f"Unsupported file type: {filepath}")


parser = argparse.ArgumentParser(description="Generate a cover letter")
parser.add_argument("--job", required=True, help="Path to job description file")
parser.add_argument("--resume", required=True, help="Path to resume file")

args = parser.parse_args()

job_description = read_file(args.job)
resume = read_file(args.resume)

result = llm.generate_cover_letter(job_description, resume)

print(f"Subject: {result.email_subject}\n")
print(f"Skills Matched: {', '.join(result.matched_skills)}\n")
print(f"Cover Letter:\n{result.cover_letter}\n")
print("--- Debug ---")
print(f"Model: {result.model}")
print(f"Tokens: {result.input_tokens} in, {result.output_tokens} out")
print(f"Cost: ${result.cost_usd:.4f}")
print(f"Attempts: {result.attempts}")