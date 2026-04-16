import anthropic
import json
import time
from dataclasses import dataclass
from prompts import SYSTEM_PROMPT
from dotenv import load_dotenv

load_dotenv()

client = anthropic.Anthropic()

MODEL = "claude-sonnet-4-20250514"



COST_PER_INPUT_TOKEN = 3.00 / 1_000_000   # $3 per 1M input tokens
COST_PER_OUTPUT_TOKEN = 15.00 / 1_000_000 # $15 per 1M output tokens


@dataclass
class CoverLetterResult:
    email_subject: str
    matched_skills: list[str]
    cover_letter: str
    model: str
    input_tokens: int
    output_tokens: int
    cost_usd: float
    attempts: int


def generate_cover_letter(job_description: str, resume: str) -> CoverLetterResult:
    max_retries = 3
    for attempt in range(max_retries):
        try:
            message = client.messages.create(
                model=MODEL,
                max_tokens=1024,
                system=SYSTEM_PROMPT,
                messages=[
                    {
                        "role": "user",
                        "content": f"Write a cover letter for this job:\n {job_description}\n\nHere is my Resume: {resume}",
                    }
                ],
            )

            raw_response = message.content[0].text
            parsed = json.loads(raw_response)

            input_tokens = message.usage.input_tokens
            output_tokens = message.usage.output_tokens
            cost = (
                input_tokens * COST_PER_INPUT_TOKEN
                + output_tokens * COST_PER_OUTPUT_TOKEN
            )

            return CoverLetterResult(
                email_subject=parsed["email_subject"],
                matched_skills=parsed["matched_skills"],
                cover_letter=parsed["cover_letter"],
                model=MODEL,
                input_tokens=input_tokens,
                output_tokens=output_tokens,
                cost_usd=cost,
                attempts=attempt + 1,
            )

        except Exception as e:
            print(f"Attempt {attempt + 1} failed: {e}")
            if attempt < max_retries - 1:
                wait = 2 ** attempt
                print(f"Retrying in {wait} seconds...")
                time.sleep(wait)
            else:
                print("All retries failed.")
                raise