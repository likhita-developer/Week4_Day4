import os
import json
import logging
from pathlib import Path
from typing import Optional

from dotenv import load_dotenv
from google import genai
from google.genai import types
from pydantic import BaseModel, Field, ValidationError


# ============================================================
# 1. PYDANTIC DATA MODELS
# ============================================================

class SkillEvidence(BaseModel):
    skill: str
    evidence: str


class ResumeData(BaseModel):
    candidate_name: Optional[str] = None
    skills: list[str] = Field(min_length=1)
    years_of_experience: Optional[float] = Field(
        default=None, ge=0, le=50
    )
    education: list[str] = Field(default_factory=list)
    strengths: list[str] = Field(default_factory=list)
    gaps: list[str] = Field(default_factory=list)
    skill_evidence: list[SkillEvidence] = Field(
        default_factory=list
    )


# ============================================================
# 2. CONFIGURATION
# ============================================================

BASE_DIR = Path(__file__).resolve().parent

ENV_PATH = BASE_DIR.parent / "Task2" / ".env"
load_dotenv(ENV_PATH)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("Gemini API key not found in Task2/.env")

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

PROMPT_PATH = BASE_DIR / "resume_prompt.txt"
RESUME_DIR = BASE_DIR / "resumes"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

MAX_ATTEMPTS = 3


# ============================================================
# 3. LOGGING CONFIGURATION
# ============================================================

logging.basicConfig(
    filename=LOG_DIR / "validation.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    force=True
)

logger = logging.getLogger(__name__)


# ============================================================
# 4. TOKEN USAGE LOGGING
# ============================================================

def log_token_usage(response, resume_name, attempt):

    usage = getattr(response, "usage_metadata", None)

    if usage:
        prompt_tokens = (
            getattr(usage, "prompt_token_count", 0) or 0
        )

        output_tokens = (
            getattr(usage, "candidates_token_count", 0) or 0
        )

        total_tokens = (
            getattr(usage, "total_token_count", 0) or 0
        )

    else:
        prompt_tokens = 0
        output_tokens = 0
        total_tokens = 0

    logger.info(
        "%s | Attempt %s | Prompt tokens: %s | "
        "Output tokens: %s | Total tokens: %s",
        resume_name,
        attempt,
        prompt_tokens,
        output_tokens,
        total_tokens
    )

    print(
        f"Token usage - Input: {prompt_tokens}, "
        f"Output: {output_tokens}, Total: {total_tokens}"
    )


# ============================================================
# 5. EMPTY RESUME HANDLING
# ============================================================

def handle_empty_resume(resume_name):

    error_message = (
        "Resume is empty. No information can be extracted."
    )

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(f"\nAttempt {attempt}: Processing {resume_name}")
        print(f"Attempt {attempt}: VALIDATION ERROR")
        print(error_message)

        logger.warning(
            "%s | Attempt %s | Validation error: %s",
            resume_name,
            attempt,
            error_message
        )

        logger.info(
            "%s | Attempt %s | "
            "Prompt tokens: 0 | Output tokens: 0 | Total tokens: 0",
            resume_name,
            attempt
        )

        print("Token usage - Input: 0, Output: 0, Total: 0")

    logger.error(
        "%s | Failed after %s attempts",
        resume_name,
        MAX_ATTEMPTS
    )

    return {
        "status": "failed",
        "resume_file": resume_name,
        "attempts": MAX_ATTEMPTS,
        "errors": [error_message],
        "message": (
            "Resume validation failed after 3 attempts "
            "because the resume is empty."
        )
    }


# ============================================================
# 6. RESUME VALIDATION AND RETRY
# ============================================================

def validate_resume(resume_text, resume_name):

    # Reject empty input before calling Gemini
    if not resume_text.strip():
        return handle_empty_resume(resume_name)

    prompt_template = PROMPT_PATH.read_text(
        encoding="utf-8"
    )

    prompt = prompt_template.replace(
        "{{resume_text}}",
        resume_text
    )

    validation_errors = []

    for attempt in range(1, MAX_ATTEMPTS + 1):

        print(f"\nAttempt {attempt}: Processing {resume_name}")

        try:

            response = client.models.generate_content(
                model=MODEL,
                contents=prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json"
                )
            )

            log_token_usage(
                response,
                resume_name,
                attempt
            )

            raw_output = response.text

            if not raw_output:
                raise ValueError(
                    "Gemini returned an empty response."
                )

            # Validate JSON using Pydantic
            validated_data = ResumeData.model_validate_json(
                raw_output
            )

            print(f"Attempt {attempt}: SUCCESS")

            logger.info(
                "%s | Attempt %s | Validation successful",
                resume_name,
                attempt
            )

            return {
                "status": "success",
                "attempts": attempt,
                "data": validated_data.model_dump()
            }

        except ValidationError as error:

            error_message = str(error)
            validation_errors.append(error_message)

            print(f"Attempt {attempt}: VALIDATION ERROR")
            print(error_message)

            logger.warning(
                "%s | Attempt %s | Validation error: %s",
                resume_name,
                attempt,
                error_message
            )

            if attempt < MAX_ATTEMPTS:

                prompt += f"""

VALIDATION FEEDBACK:

Your previous JSON response failed Pydantic validation.

Error details:
{error_message}

Correct the invalid fields and return valid JSON.

Important instructions:
- Never invent information.
- If years_of_experience is greater than 50,
  use null and mention the stated value in gaps.
- Do not invent skills to fill an empty skills list.
- Every skill evidence item must be an object
  containing skill and evidence.
- Preserve all correctly extracted information.
- Return only JSON matching ResumeData.
"""

        except Exception as error:

            error_message = str(error)
            validation_errors.append(error_message)

            print(f"Attempt {attempt}: PROCESSING ERROR")
            print(error_message)

            logger.exception(
                "%s | Attempt %s | Processing error",
                resume_name,
                attempt
            )

            if attempt < MAX_ATTEMPTS:

                prompt += f"""

PREVIOUS ERROR:
{error_message}

Please try again.

Return only valid JSON matching ResumeData.
Do not invent information.
"""

    print(
        f"\nFAILED: {resume_name} "
        f"after {MAX_ATTEMPTS} attempts"
    )

    logger.error(
        "%s | Failed after %s attempts",
        resume_name,
        MAX_ATTEMPTS
    )

    return {
        "status": "failed",
        "resume_file": resume_name,
        "attempts": MAX_ATTEMPTS,
        "errors": validation_errors,
        "message": "Resume validation failed after 3 attempts."
    }


# ============================================================
# 7. PROCESS AND SAVE RESUME
# ============================================================

def process_resume(resume_path):

    print("\n" + "=" * 60)
    print(f"RESUME: {resume_path.name}")
    print("=" * 60)

    resume_text = resume_path.read_text(
        encoding="utf-8"
    ).strip()

    result = validate_resume(
        resume_text,
        resume_path.name
    )

    output_path = (
        OUTPUT_DIR / (resume_path.stem + "_result.json")
    )

    with open(
        output_path,
        "w",
        encoding="utf-8"
    ) as file:

        json.dump(
            result,
            file,
            indent=4,
            ensure_ascii=False
        )

    print(f"\nResult saved: {output_path.name}")

    return result


# ============================================================
# 8. MAIN FUNCTION
# ============================================================

def main():

    print("=" * 60)
    print("       RESUME VALIDATION AND RETRY SYSTEM")
    print("=" * 60)

    resume_files = [
        RESUME_DIR / "messy_resume.txt",
        RESUME_DIR / "empty_resume.txt"
    ]

    successful = 0
    failed = 0

    for resume_path in resume_files:

        if not resume_path.exists():

            print(f"File not found: {resume_path}")
            continue

        result = process_resume(resume_path)

        if result["status"] == "success":
            successful += 1
        else:
            failed += 1

    print("\n" + "=" * 60)
    print("             FINAL SUMMARY")
    print("=" * 60)

    print(f"Total resumes: {successful + failed}")
    print(f"Successful: {successful}")
    print(f"Failed: {failed}")

    print(f"Output folder: {OUTPUT_DIR}")
    print(f"Log file: {LOG_DIR / 'validation.log'}")

    print("=" * 60)


if __name__ == "__main__":
    main()