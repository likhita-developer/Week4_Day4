Week 4 - Day 4: AI Resume Analyzer

Task 1: Resume Input Handling

Project Overview

The AI Resume Analyzer is a Python-based project that extracts, cleans, and analyzes text from PDF and TXT resume files.

The project handles different resume formats, validates input files, and generates character and token counts.

Objectives

- Collect 8 dummy sample resumes.
- Extract text from PDF files using PyMuPDF.
- Read plain text files using Python.
- Clean extracted resume content.
- Handle empty and scanned PDFs.
- Calculate character and token counts.
- Generate a CSV processing report.

Technologies Used

- Python 3
- PyMuPDF
- tiktoken
- Regular Expressions
- CSV
- pathlib

Project Structure

Week4_Day4/
│
├── resumes/
│   ├── resume_01.txt
│   ├── resume_02.txt
│   ├── resume_03.txt
│   ├── resume_04.txt
│   ├── resume_05.txt
│   ├── resume_06.txt
│   ├── resume_07.txt
│   ├── resume_08.pdf
│   └── scanned.pdf
│
├── output/
│   └── resume_report.csv
│
├── resume_parser.py
├── requirements.txt
└── README.md

Implementation Details

1. Resume Input Handling

Implemented "read_resume(path)" to:

- Read PDF files using PyMuPDF.
- Read TXT files using Python file handling.
- Validate file existence and supported extensions.

2. Text Cleaning

Implemented "clean_text(text)" to:

- Remove extra spaces.
- Remove page numbers.
- Remove common resume headers.
- Normalize line breaks.
- Remove excessive blank lines.

3. Character and Token Counting

- Character count using Python "len()".
- Token count using the "tiktoken" tokenizer with "cl100k_base".

4. Error Handling

The program handles:

- Missing files.
- Unsupported file formats.
- Empty text files.
- PDFs without extractable text, including scanned-style PDFs.

Installation

Install the required dependencies:

pip install -r requirements.txt

Execution

Run the program:

python resume_parser.py

Expected Output

The program displays the filename, character count, and token count for each successfully processed resume.

Files without extractable text display a clear error message.

Output Report

The generated report is saved as:

"output/resume_report.csv"

The CSV contains:

- Filename
- Character count
- Token count
- Processing status

Testing Results

- 7 TXT resumes processed successfully.
- 1 PDF resume processed successfully.
- 1 blank PDF tested for empty/scanned-style PDF handling.
- Character and token counts generated.
- CSV report generated successfully.

Conclusion

Task 1 successfully implements resume input handling, PDF and TXT text extraction, text cleaning, input validation, error handling, and character and token counting for the AI Resume Analyzer project.