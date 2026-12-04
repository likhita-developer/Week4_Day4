Manual Verification Report – Task 2

AI Resume Analyzer – Extraction Prompt and Schema

1. Objective

To manually verify the information extracted by the Gemini API against the original resumes and identify extraction errors.

2. Verification Results

Resume| Candidate Name| Errors Found
resume_01.txt| John Smith| 1
resume_02.txt| Priya Sharma| 0
resume_03.txt| Rahul Kumar| 0
Total| 3 Resumes| 1

3. Error Details

Resume 01 – John Smith

- Missing skill: Data Analysis.
- The original resume mentions Data Analysis in the professional summary.
- The extracted JSON did not include this skill in the skills array.

Resume 02 – Priya Sharma

- All verified fields matched the original resume.
- No extraction errors identified.

Resume 03 – Rahul Kumar

- All verified fields matched the original resume.
- No extraction errors identified.

4. Overall Processing Results

- Total resumes processed: 8
- Successfully processed: 8
- Failed: 0
- Manually verified: 3
- Total errors identified: 1

5. Conclusion

The Gemini API successfully processed all 8 resumes and generated structured JSON outputs according to the defined schema.

Manual verification of 3 resumes identified only one extraction error, which was a missing skill in the first resume.

The extraction prompt successfully followed the constraints of avoiding invented information and using null values when experience details were unavailable.