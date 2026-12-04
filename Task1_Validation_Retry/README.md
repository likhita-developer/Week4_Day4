Task 1 – Resume Validation and Retry System

Objective

Build a resume validation system using Pydantic and Gemini API. The system validates extracted resume information and retries when validation errors occur.

Concepts Covered

- Pydantic BaseModel and Field validation
- JSON validation using "model_validate_json()"
- Automatic retry mechanism
- Validation feedback to the LLM
- Token usage logging
- Error handling and failure responses

Project Structure

Task1_Validation_Retry/
├── resumes/
│   ├── messy_resume.txt
│   └── empty_resume.txt
├── output/
│   ├── messy_resume_result.json
│   └── empty_resume_result.json
├── logs/
│   └── validation.log
├── resume_validator.py
├── resume_prompt.txt
├── requirements.txt
├── README.md
└── .gitignore

Validation Rules

- Candidate name can be a string or null.
- Skills must contain at least one item.
- Years of experience must be between 0 and 50.
- Education, strengths, gaps, and skill evidence are validated.
- Invalid responses receive feedback and are retried up to three times.
- Empty resumes are rejected without inventing information.

Test Results

Test| Result
Messy resume| Successful after retries
Empty resume| Failed after 3 attempts
Token usage| Logged
JSON output| Generated
Validation logs| Generated

Execution

pip install -r requirements.txt
python -m py_compile resume_validator.py
python resume_validator.py

Output Files

- "messy_resume_result.json"
- "empty_resume_result.json"
- "validation.log"

Conclusion

Successfully implemented a Pydantic-based resume validation and retry system with Gemini API integration, validation feedback, token usage logging, and empty-resume handling.