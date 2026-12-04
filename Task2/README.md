Task 2 – Extraction Prompt and Schema

AI Resume Analyzer

Objective

Extract structured candidate information from resumes using the Gemini API and a predefined JSON schema.

Technologies Used

- Python
- Google Gemini API
- Google GenAI SDK
- PyMuPDF
- JSON Schema

Project Structure

Task2/
│
├── schemas/
│   └── resume_schema.json
│
├── prompts/
│   └── resume_extraction_v1.txt
│
├── output/
│   ├── resume_01.json
│   ├── resume_02.json
│   └── ...
│
├── extract_resume.py
├── manual_verification_report.md
├── requirements.txt
├── .env
└── README.md

Implementation

1. Designed a JSON schema for candidate information.
2. Created a system prompt with Role, Task, Output Format, and Constraints.
3. Used Gemini API with JSON response mode.
4. Set temperature to 0 for consistent extraction.
5. Processed 8 resumes.
6. Saved extracted information as individual JSON files.
7. Added skill evidence as a bonus field.

Extracted Fields

- candidate_name
- skills
- years_of_experience
- education
- strengths
- gaps
- skill_evidence

Manual Verification

Metric| Result
Total resumes processed| 8
Successful| 8
Failed| 0
Manually verified| 3
Errors identified| 1

Error Analysis

One missing skill, Data Analysis, was identified in the first resume. No errors were identified in the other two manually verified resumes.

Conclusion

The Gemini API successfully extracted structured information from all 8 resumes. The JSON schema ensured consistent output, while the extraction prompt reduced unsupported assumptions and missing information.

Security

The Gemini API key is stored in a local ".env" file and should not be committed to GitHub.