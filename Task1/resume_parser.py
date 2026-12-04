import re
import csv
import pymupdf as fitz
import tiktoken
from pathlib import Path


# Initialize tokenizer
tokenizer = tiktoken.get_encoding("cl100k_base")


def clean_text(text):
    """Clean extracted resume text."""

    # Normalize line endings
    text = text.replace("\r\n", "\n").replace("\r", "\n")

    # Remove page numbers such as Page 1, Page 1 of 2
    text = re.sub(
        r"(?im)^\s*(?:page\s+)?\d+\s*(?:of\s+\d+)?\s*$",
        "",
        text
    )

    # Remove common document headers
    text = re.sub(
        r"(?im)^\s*(resume|curriculum vitae)\s*$",
        "",
        text
    )

    # Remove extra spaces
    text = re.sub(r"[ \t]+", " ", text)

    # Remove excessive blank lines
    text = re.sub(r"\n{3,}", "\n\n", text)

    return text.strip()


def read_resume(path):
    """Read and extract text from PDF or TXT resume."""

    path = Path(path)

    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")

    extension = path.suffix.lower()

    if extension == ".pdf":
        try:
            with fitz.open(path) as document:
                raw_text = "\n".join(
                    page.get_text("text") for page in document
                )
        except Exception as error:
            raise ValueError(f"Unable to read PDF: {error}")

    elif extension == ".txt":
        try:
            raw_text = path.read_text(
                encoding="utf-8",
                errors="replace"
            )
        except Exception as error:
            raise ValueError(f"Unable to read text file: {error}")

    else:
        raise ValueError("Unsupported file format. Use PDF or TXT.")

    cleaned_text = clean_text(raw_text)

    if not cleaned_text:
        if extension == ".pdf":
            raise ValueError(
                "No text found (empty or scanned PDF)."
            )
        else:
            raise ValueError("No text found (empty TXT file).")

    return cleaned_text


def count_tokens(text):
    """Count tokens using tiktoken."""

    return len(tokenizer.encode(text))


def main():

    resume_folder = Path("resumes")
    output_folder = Path("output")

    output_folder.mkdir(exist_ok=True)

    resume_files = sorted(
        list(resume_folder.glob("*.txt")) +
        list(resume_folder.glob("*.pdf"))
    )

    if not resume_files:
        print("No resume files found!")
        return

    results = []

    print("=" * 60)
    print("          AI RESUME ANALYZER - INPUT REPORT")
    print("=" * 60)

    for resume_path in resume_files:

        try:
            text = read_resume(resume_path)

            characters = len(text)
            tokens = count_tokens(text)

            print(
                f"{resume_path.name}: "
                f"{characters} characters, {tokens} tokens"
            )

            results.append({
                "filename": resume_path.name,
                "characters": characters,
                "tokens": tokens,
                "status": "Success"
            })

        except (ValueError, FileNotFoundError) as error:

            print(f"{resume_path.name}: Error - {error}")

            results.append({
                "filename": resume_path.name,
                "characters": 0,
                "tokens": 0,
                "status": f"Error - {error}"
            })

    # Save report as CSV
    report_path = output_folder / "resume_report.csv"

    with open(report_path, "w", newline="", encoding="utf-8") as file:
        writer = csv.DictWriter(
            file,
            fieldnames=[
                "filename",
                "characters",
                "tokens",
                "status"
            ]
        )

        writer.writeheader()
        writer.writerows(results)

    print("=" * 60)
    print(f"Report saved to: {report_path}")
    print("=" * 60)


if __name__ == "__main__":
    main()