Week 4 Day 4 – Task 2: Job Description Matching

1. Project Objective

The objective of this project is to compare extracted resume information against job descriptions using an LLM-based matching system.

Two entry-level job descriptions were created:

- Python Developer
- Data Analyst

Eight extracted resumes were evaluated against both job descriptions.

2. Technologies Used

- Python
- Google Gemini API
- JSON
- CSV
- python-dotenv
- Regular Expressions

3. Project Requirements

- Created two job descriptions.
- Designed a structured resume matching prompt.
- Compared extracted resume data with job requirements.
- Generated match scores between 0 and 100.
- Identified matched and missing skills.
- Generated reasoning for each candidate-job match.
- Ran every candidate-job pair twice using temperature 0.
- Generated candidate rankings for both jobs.
- Compared LLM scores with deterministic keyword scores.
- Documented fairness risks and the importance of human review.

4. Project Structure

Task2_Job_Description_Matching/
│
├── job_descriptions/
│   ├── python_developer.txt
│   └── data_analyst.txt
│
├── prompts/
│   └── resume_matching_prompt.txt
│
├── output/
│   ├── llm_matching_results.csv
│   ├── consistency_report.csv
│   ├── python_developer_ranking.csv
│   ├── data_analyst_ranking.csv
│   ├── keyword_comparison.csv
│   └── fairness_note.md
│
├── logs/
│   └── matching.log
│
├── match_resumes.py
├── requirements.txt
├── README.md
└── .gitignore

5. Execution Results

- Total resumes processed: 8
- Total job descriptions: 2
- Total candidate-job combinations: 16
- Evaluations per combination: 2
- Total LLM evaluations: 32
- Successful evaluations: 32
- Failed evaluations: 0

6. Candidate Rankings

Python Developer

Rank| Candidate| Average LLM Score
1| John Smith| 65.0
2| Rahul Kumar| 36.5
3| Priya Sharma| 35.0
4| Anjali Reddy| 35.0
5| Sneha Patel| 35.0
6| Vikram Rao| 35.0
7| Meera Sharma| 35.0
8| Arjun Kumar| 15.0

Data Analyst

Rank| Candidate| Average LLM Score
1| Priya Sharma| 70.0
2| Vikram Rao| 62.5
3| Sneha Patel| 60.0
4| John Smith| 50.0
5| Rahul Kumar| 40.0
6| Meera Sharma| 30.0
7| Anjali Reddy| 15.0
8| Arjun Kumar| 10.0

7. Consistency Analysis

Each candidate-job combination was evaluated twice using temperature 0.

- 14 out of 16 combinations received identical scores.
- Rahul Kumar's Python Developer score differed by 3 points.
- Vikram Rao's Data Analyst score differed by 5 points.
- All 16 combinations were within the project's 5-point consistency threshold.

Temperature 0 improves repeatability but does not guarantee identical results.

8. Bonus: Keyword Matching Comparison

A deterministic keyword matching method was implemented.

Formula:

Keyword Score = (Matched Required Skills / Total Required Skills) × 100

The keyword scores were compared with the average LLM scores.

The results showed that LLM scores and keyword scores can differ because the LLM evaluates contextual information, whereas keyword matching checks the extracted skill list and predefined skill aliases.

9. Fairness Considerations

Automated resume scoring may reflect bias in training data and disadvantage certain candidate groups.

Different wording for equivalent skills may cause keyword-based systems to overlook relevant experience.

Automated scores should support shortlisting rather than independently determine hiring decisions.

Human reviewers should verify resume evidence, assess candidates consistently, and allow candidates an opportunity for correction.

10. Conclusion

The project successfully implemented an LLM-based job description matching system using Google Gemini.

All eight resumes were evaluated against both job descriptions, producing 32 successful evaluations.

Candidate rankings, consistency reports, keyword comparisons, and fairness considerations were generated.

Human review remains essential for responsible recruitment decisions.