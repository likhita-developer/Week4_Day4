import json
import os
from pathlib import Path

import pymupdf
from dotenv import load_dotenv
from google import genai
from google.genai import types


# Configuration
MODEL_NAME = "gemini-3.5-flash-lite"

TASK2_DIR = Path(__file__).resolve().parent
PROJECT_DIR = TASK2_DIR.parent

PROMPT_PATH = TASK2_DIR / "prompts" / "resume_extraction_v1.txt"
SCHEMA_PATH = TASK2_DIR / "schemas" / "resume_schema.json"
OUTPUT_DIR = TASK2_DIR / "output"

# Load API key from Task 2 .env file
load_dotenv(TASK2_DIR / ".env")

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file")

client = genai.Client(api_key=API_KEY)


def find_resume_folder():
    """Locate the Task 1 resumes folder."""

    folders = list(PROJECT_DIR.glob("*/resumes"))

    if len(folders) != 1:
        raise FileNotFoundError(
            "Could not identify exactly one Task 1 resumes folder. "
            "Check your project folder structure."
        )

    return folders[0]


def read_resume(path):
    """Extract text from PDF or TXT files."""

    path = Path(path)

    if path.suffix.lower() == ".pdf":
        with pymupdf.open(path) as document:
            text = "\n".join(
                page.get_text("text") for page in document
            )

    elif path.suffix.lower() == ".txt":
        text = path.read_text(encoding="utf-8", errors="replace")

    else:
        raise ValueError("Unsupported resume format")

    text = "\n".join(line.strip() for line in text.splitlines())
    text = "\n".join(line for line in text.splitlines() if line)

    if not text.strip():
        raise ValueError("No extractable resume text found")

    return text


def extract_resume(resume_text, system_prompt, schema):
    """Extract structured information using Gemini JSON mode."""

    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=resume_text,
        config=types.GenerateContentConfig(
            system_instruction=system_prompt,
            temperature=0,
            response_mime_type="application/json",
            response_json_schema=schema
        )
    )

    if not response.text:
        raise ValueError("Gemini returned an empty response")

    return json.loads(response.text)


def main():

    OUTPUT_DIR.mkdir(exist_ok=True)

    resume_folder = find_resume_folder()

    # Load schema
    with open(SCHEMA_PATH, "r", encoding="utf-8") as file:
        schema = json.load(file)

    # Load prompt
    prompt_template = PROMPT_PATH.read_text(encoding="utf-8")

    # Separate system instructions from resume placeholder
    system_prompt = prompt_template.split(
        "RESUME TEXT:"
    )[0].strip()

    resume_files = sorted(
        list(resume_folder.glob("resume_*.txt")) +
        list(resume_folder.glob("resume_*.pdf"))
    )

    print("=" * 60)
    print("       AI RESUME ANALYZER - TASK 2")
    print("=" * 60)

    print(f"Model: {MODEL_NAME}")
    print(f"Resumes found: {len(resume_files)}")

    success_count = 0
    error_count = 0

    for resume_path in resume_files:

        print(f"\nProcessing: {resume_path.name}")

        try:
            resume_text = read_resume(resume_path)

            extracted_data = extract_resume(
                resume_text,
                system_prompt,
                schema
            )

            output_path = OUTPUT_DIR / (
                resume_path.stem + ".json"
            )

            with open(
                output_path,
                "w",
                encoding="utf-8"
            ) as file:
                json.dump(
                    extracted_data,
                    file,
                    indent=4,
                    ensure_ascii=False
                )

            print(f"Success: {output_path.name}")
            success_count += 1

        except Exception as error:
            print(f"Error: {error}")
            error_count += 1

    print("\n" + "=" * 60)
    print("EXTRACTION SUMMARY")
    print("=" * 60)
    print(f"Total resumes: {len(resume_files)}")
    print(f"Successful: {success_count}")
    print(f"Failed: {error_count}")
    print(f"Output folder: {OUTPUT_DIR}")
    print("=" * 60)


if __name__ == "__main__":
    main()