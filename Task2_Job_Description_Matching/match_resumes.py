import json
import csv
import os
import re
import time
import logging
from pathlib import Path
from statistics import mean

from dotenv import load_dotenv
from google import genai
from google.genai import types


# --------------------------------------------------
# 1. PROJECT PATHS AND CONFIGURATION
# --------------------------------------------------

BASE_DIR = Path(__file__).resolve().parent

RESUME_DIR = BASE_DIR.parent / "Task2" / "output"
JOB_DIR = BASE_DIR / "job_descriptions"
PROMPT_FILE = BASE_DIR / "prompts" / "resume_matching_prompt.txt"
OUTPUT_DIR = BASE_DIR / "output"
LOG_DIR = BASE_DIR / "logs"

OUTPUT_DIR.mkdir(exist_ok=True)
LOG_DIR.mkdir(exist_ok=True)

ENV_PATH = BASE_DIR.parent / "Task2" / ".env"
load_dotenv(ENV_PATH)

API_KEY = os.getenv("GEMINI_API_KEY")

if not API_KEY:
    raise ValueError(
        "GEMINI_API_KEY not found. Check the .env file in Task2."
    )

client = genai.Client(api_key=API_KEY)

MODEL = "gemini-3.5-flash-lite"

logging.basicConfig(
    filename=LOG_DIR / "matching.log",
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s"
)


# --------------------------------------------------
# 2. LOAD MATCHING PROMPT
# --------------------------------------------------

with open(PROMPT_FILE, "r", encoding="utf-8") as file:
    MATCHING_PROMPT = file.read()


# --------------------------------------------------
# 3. JOB SKILL DEFINITIONS
# --------------------------------------------------

JOB_SKILLS = {
    "Python Developer": [
        "Python",
        "Object-Oriented Programming",
        "Data Structures and Algorithms",
        "SQL",
        "REST APIs",
        "Git and GitHub",
        "Debugging",
        "Problem Solving"
    ],
    "Data Analyst": [
        "Python",
        "SQL",
        "Excel",
        "Pandas",
        "NumPy",
        "Data Visualization",
        "Statistics",
        "Data Cleaning",
        "Data Analysis",
        "Problem Solving"
    ]
}


# --------------------------------------------------
# 4. HELPER FUNCTIONS
# --------------------------------------------------

def normalize_skill(skill):
    """Normalize skill names for deterministic comparison."""

    skill = skill.lower().strip()
    skill = re.sub(r"[^a-z0-9 ]", " ", skill)
    skill = re.sub(r"\s+", " ", skill)

    aliases = {
        "oop": "object oriented programming",
        "object oriented programming": "object oriented programming",
        "rest api": "rest apis",
        "restful api": "rest apis",
        "restful apis": "rest apis",
        "github": "git and github",
        "git": "git and github",
        "data structures": "data structures and algorithms",
        "algorithms": "data structures and algorithms",
        "data visualization": "data visualization",
        "data viz": "data visualization"
    }

    return aliases.get(skill, skill)


def calculate_keyword_score(resume, job_title):
    """Calculate deterministic keyword overlap score."""

    resume_skills = resume.get("skills", [])

    normalized_resume = {
        normalize_skill(skill)
        for skill in resume_skills
    }

    required_skills = JOB_SKILLS[job_title]

    matched = [
        skill for skill in required_skills
        if normalize_skill(skill) in normalized_resume
    ]

    score = round(
        len(matched) / len(required_skills) * 100, 2
    )

    return score, matched


def extract_json(response_text):
    """Parse JSON returned by Gemini."""

    text = response_text.strip()

    if text.startswith("```"):
        text = re.sub(r"^```(?:json)?\s*", "", text)
        text = re.sub(r"\s*```$", "", text)

    return json.loads(text)


# --------------------------------------------------
# 5. GEMINI MATCHING FUNCTION
# --------------------------------------------------

def evaluate_resume(resume, job_description, job_title):

    resume_json = json.dumps(resume, ensure_ascii=False)

    user_prompt = f"""
{MATCHING_PROMPT}

JOB DESCRIPTION:
{job_description}

EXTRACTED RESUME DATA:
{resume_json}

Evaluate this candidate for the job.
Return only the required JSON.
"""

    for attempt in range(1, 4):

        try:
            response = client.models.generate_content(
                model=MODEL,
                contents=user_prompt,
                config=types.GenerateContentConfig(
                    temperature=0,
                    response_mime_type="application/json"
                )
            )

            result = extract_json(response.text)

            score = float(result["score"])

            if not 0 <= score <= 100:
                raise ValueError("Score must be between 0 and 100.")

            if not isinstance(result["matched_skills"], list):
                raise ValueError("matched_skills must be a list.")

            if not isinstance(result["missing_skills"], list):
                raise ValueError("missing_skills must be a list.")

            if not isinstance(result["reasoning"], str):
                raise ValueError("reasoning must be a string.")

            return {
                "score": round(score, 2),
                "matched_skills": result["matched_skills"],
                "missing_skills": result["missing_skills"],
                "reasoning": result["reasoning"]
            }

        except Exception as error:
            logging.warning(
                "%s attempt %s failed: %s",
                job_title, attempt, error
            )

            if attempt < 3:
                time.sleep(3 * attempt)

    return {
        "score": None,
        "matched_skills": [],
        "missing_skills": [],
        "reasoning": "Evaluation failed after 3 attempts."
    }


# --------------------------------------------------
# 6. LOAD JOB DESCRIPTIONS
# --------------------------------------------------

jobs = {}

job_files = {
    "Python Developer": "python_developer.txt",
    "Data Analyst": "data_analyst.txt"
}

for title, filename in job_files.items():

    path = JOB_DIR / filename

    with open(path, "r", encoding="utf-8") as file:
        jobs[title] = file.read()


# --------------------------------------------------
# 7. LOAD ALL EIGHT RESUMES
# --------------------------------------------------

resume_files = sorted(RESUME_DIR.glob("resume_*.json"))

if len(resume_files) != 8:
    raise ValueError(
        f"Expected 8 resume JSON files, found {len(resume_files)} "
        f"in {RESUME_DIR}"
    )

resumes = []

for path in resume_files:

    with open(path, "r", encoding="utf-8") as file:
        resume = json.load(file)

    resumes.append((path.name, resume))


# --------------------------------------------------
# 8. RUN EACH RESUME AGAINST BOTH JOBS TWICE
# --------------------------------------------------

results = []

total_pairs = len(resumes) * len(jobs)
completed_pairs = 0

for resume_filename, resume in resumes:

    candidate_name = (
        resume.get("candidate_name") or resume_filename
    )

    for job_title, job_description in jobs.items():

        completed_pairs += 1

        print("\n" + "=" * 60)
        print(f"Candidate: {candidate_name}")
        print(f"Job: {job_title}")
        print(f"Pair: {completed_pairs}/{total_pairs}")
        print("=" * 60)

        keyword_score, keyword_matches = (
            calculate_keyword_score(resume, job_title)
        )

        for run_number in (1, 2):

            print(f"Running evaluation {run_number}/2...")

            evaluation = evaluate_resume(
                resume,
                job_description,
                job_title
            )

            results.append({
                "resume_file": resume_filename,
                "candidate_name": candidate_name,
                "job_title": job_title,
                "run_number": run_number,
                "llm_score": evaluation["score"],
                "matched_skills": "; ".join(
                    evaluation["matched_skills"]
                ),
                "missing_skills": "; ".join(
                    evaluation["missing_skills"]
                ),
                "reasoning": evaluation["reasoning"],
                "keyword_score": keyword_score,
                "keyword_matches": "; ".join(keyword_matches)
            })

            print("LLM score:", evaluation["score"])

            time.sleep(1)


# --------------------------------------------------
# 9. SAVE DETAILED LLM RESULTS
# --------------------------------------------------

results_file = OUTPUT_DIR / "llm_matching_results.csv"

fieldnames = list(results[0].keys())

with open(results_file, "w", newline="", encoding="utf-8-sig") as file:

    writer = csv.DictWriter(file, fieldnames=fieldnames)
    writer.writeheader()
    writer.writerows(results)


# --------------------------------------------------
# 10. CHECK CONSISTENCY BETWEEN TWO RUNS
# --------------------------------------------------

consistency_results = []

for resume_filename, resume in resumes:

    candidate_name = (
        resume.get("candidate_name") or resume_filename
    )

    for job_title in jobs:

        pair_results = [
            row for row in results
            if row["resume_file"] == resume_filename
            and row["job_title"] == job_title
        ]

        run1 = next(
            row for row in pair_results
            if row["run_number"] == 1
        )

        run2 = next(
            row for row in pair_results
            if row["run_number"] == 2
        )

        score1 = run1["llm_score"]
        score2 = run2["llm_score"]

        if score1 is not None and score2 is not None:

            difference = round(abs(score1 - score2), 2)
            average_score = round(mean([score1, score2]), 2)

            consistency_status = (
                "Consistent" if difference <= 5
                else "Needs Review"
            )

        else:
            difference = None
            average_score = None
            consistency_status = "Evaluation Failed"

        consistency_results.append({
            "candidate_name": candidate_name,
            "resume_file": resume_filename,
            "job_title": job_title,
            "score_run_1": score1,
            "score_run_2": score2,
            "average_llm_score": average_score,
            "score_difference": difference,
            "consistency_status": consistency_status
        })


consistency_file = OUTPUT_DIR / "consistency_report.csv"

with open(
    consistency_file, "w", newline="", encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(consistency_results[0].keys())
    )

    writer.writeheader()
    writer.writerows(consistency_results)


# --------------------------------------------------
# 11. GENERATE RANKING TABLES
# --------------------------------------------------

for job_title in jobs:

    job_results = [
        row for row in consistency_results
        if row["job_title"] == job_title
        and row["average_llm_score"] is not None
    ]

    job_results.sort(
        key=lambda row: row["average_llm_score"],
        reverse=True
    )

    ranking_rows = []

    for rank, row in enumerate(job_results, start=1):

        ranking_rows.append({
            "rank": rank,
            "candidate_name": row["candidate_name"],
            "average_llm_score": row["average_llm_score"],
            "keyword_score": next(
                item["keyword_score"] for item in results
                if item["resume_file"] == row["resume_file"]
                and item["job_title"] == job_title
            ),
            "score_difference": row["score_difference"],
            "consistency_status": row["consistency_status"]
        })

    ranking_file = OUTPUT_DIR / (
        job_title.lower().replace(" ", "_") + "_ranking.csv"
    )

    with open(
        ranking_file, "w", newline="", encoding="utf-8-sig"
    ) as file:

        writer = csv.DictWriter(
            file,
            fieldnames=list(ranking_rows[0].keys())
            if ranking_rows else [
                "rank", "candidate_name", "average_llm_score",
                "keyword_score", "score_difference",
                "consistency_status"
            ]
        )

        writer.writeheader()
        writer.writerows(ranking_rows)


# --------------------------------------------------
# 12. KEYWORD VS LLM SCORE COMPARISON
# --------------------------------------------------

comparison_rows = []

for row in consistency_results:

    if row["average_llm_score"] is None:
        continue

    keyword_score = next(
        item["keyword_score"] for item in results
        if item["resume_file"] == row["resume_file"]
        and item["job_title"] == row["job_title"]
    )

    comparison_rows.append({
        "candidate_name": row["candidate_name"],
        "job_title": row["job_title"],
        "llm_average_score": row["average_llm_score"],
        "keyword_score": keyword_score,
        "score_difference": round(
            abs(row["average_llm_score"] - keyword_score), 2
        )
    })


comparison_file = OUTPUT_DIR / "keyword_comparison.csv"

with open(
    comparison_file, "w", newline="", encoding="utf-8-sig"
) as file:

    writer = csv.DictWriter(
        file,
        fieldnames=list(comparison_rows[0].keys())
        if comparison_rows else [
            "candidate_name", "job_title", "llm_average_score",
            "keyword_score", "score_difference"
        ]
    )

    writer.writeheader()
    writer.writerows(comparison_rows)


# --------------------------------------------------
# 13. CREATE FOUR-LINE FAIRNESS NOTE
# --------------------------------------------------

fairness_note = """1. Automated resume scoring may reflect bias in training data and unfairly disadvantage certain candidate groups.
2. Candidates may use different wording for the same skills, causing keyword-based systems to miss relevant experience.
3. Automated scores should support shortlisting, not make final hiring decisions independently.
4. Human reviewers should verify resume evidence, assess candidates consistently, and provide an opportunity for correction.
"""

with open(
    OUTPUT_DIR / "fairness_note.md",
    "w",
    encoding="utf-8"
) as file:

    file.write(fairness_note)


# --------------------------------------------------
# 14. FINAL SUMMARY
# --------------------------------------------------

successful = sum(
    1 for row in results
    if row["llm_score"] is not None
)

failed = len(results) - successful

print("\n" + "=" * 60)
print("JOB DESCRIPTION MATCHING COMPLETED")
print("=" * 60)

print("Resumes processed:", len(resumes))
print("Job descriptions:", len(jobs))
print("Expected evaluations:", len(resumes) * len(jobs) * 2)
print("Successful evaluations:", successful)
print("Failed evaluations:", failed)

print("\nGenerated files:")
for path in sorted(OUTPUT_DIR.glob("*")):
    print("-", path.name)

print("\nCheck the output folder for rankings and reports.")