import json
import os
import sqlite3
from datetime import datetime
from pathlib import Path

from dotenv import load_dotenv
import streamlit as st
from streamlit.errors import StreamlitSecretNotFoundError

load_dotenv()
ROOT = Path(__file__).resolve().parent
DATABASE = ROOT / "ai_interviewer.db"


def env(name: str, default: str = "") -> str:
    value = os.getenv(name)
    if value:
        return value
    try:
        secret = st.secrets.get(name)
    except StreamlitSecretNotFoundError:
        return default
    return str(secret) if secret else default


def create_database():
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            CREATE TABLE IF NOT EXISTS interview_reports (
                session_id TEXT PRIMARY KEY,
                account_id TEXT NOT NULL DEFAULT '',
                candidate_name TEXT,
                target_role TEXT,
                mode TEXT,
                overall_score REAL,
                report_json TEXT,
                created_at TEXT
            )
            """
        )
        columns = {
            row[1] for row in db.execute("PRAGMA table_info(interview_reports)").fetchall()
        }
        if "account_id" not in columns:
            db.execute(
                "ALTER TABLE interview_reports ADD COLUMN account_id TEXT NOT NULL DEFAULT ''"
            )
        db.execute(
            "CREATE INDEX IF NOT EXISTS idx_interview_reports_account "
            "ON interview_reports (account_id, created_at DESC)"
        )


def calculate_overall_score(answer_items: list[dict]) -> tuple[float, dict]:
    weights = {
        "technical_knowledge": 0.30,
        "problem_solving": 0.20,
        "resume_project_understanding": 0.20,
        "communication": 0.20,
        "behavioural_judgement": 0.10,
    }
    aliases = {
        "technical": "technical_knowledge",
        "resume_project": "resume_project_understanding",
        "problem_solving": "problem_solving",
        "behavioural": "behavioural_judgement",
    }
    totals = {dimension: [] for dimension in weights}
    for item in answer_items:
        evaluation = item["evaluation"]
        scores = evaluation.get("dimension_scores", {})
        if scores:
            for dimension, score in scores.items():
                key = aliases.get(dimension, dimension)
                if key in totals:
                    totals[key].append(float(score))
        else:
            key = aliases.get(item["question"].get("category"), "communication")
            if key in totals:
                totals[key].append(float(evaluation.get("score", 0)))

    category_scores = {
        dimension: round(sum(values) / len(values), 1)
        for dimension, values in totals.items()
        if values
    }
    applicable_weight = sum(weights[dimension] for dimension in category_scores)
    overall = 0.0
    if applicable_weight:
        overall = round(sum(
            (category_scores[dimension] / 5) * weights[dimension] * 100 / applicable_weight
            for dimension in category_scores
        ), 1)
    return overall, category_scores


def create_report(session_id: str, candidate_name: str, target_role: str, answers: list[dict],
                  overall_score: float, category_scores: dict) -> dict:
    strengths = []
    improvement_areas = []
    feedback = []
    for item in answers:
        evaluation = item["evaluation"]
        strengths.extend(evaluation.get("strengths", [])[:1])
        improvement_areas.extend(evaluation.get("gaps", [])[:1])
        feedback.append({
            "question": item["question"]["question_text"],
            "answer": item["answer"],
            "strengths": evaluation.get("strengths", []),
            "gaps": evaluation.get("gaps", []),
            "improvement_suggestion": evaluation.get("improvement_suggestion", ""),
            "confidence": evaluation.get("confidence", "low"),
        })
    return {
        "session_id": session_id,
        "candidate_name": candidate_name,
        "target_role": target_role,
        "mode": "text",
        "overall_score": overall_score,
        "category_scores": category_scores,
        "summary": f"You completed {len(answers)} answer(s) with an overall practice score of {overall_score:.1f}/100.",
        "strengths": list(dict.fromkeys(strengths))[:5],
        "improvement_areas": list(dict.fromkeys(improvement_areas))[:5],
        "practice_plan": [
            "Use the STAR structure for behavioural answers.",
            "Support technical claims with examples and trade-offs.",
            "Quantify project outcomes where possible.",
        ],
        "answer_feedback": feedback,
        "disclaimer": "This is AI-generated practice feedback, not a hiring decision.",
    }


def save_interview(report: dict, account_id: str):
    create_database()
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            """
            INSERT OR REPLACE INTO interview_reports
            (session_id, account_id, candidate_name, target_role, mode, overall_score, report_json, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                report["session_id"], account_id, report["candidate_name"], report["target_role"],
                report["mode"], report["overall_score"], json.dumps(report),
                datetime.utcnow().isoformat(),
            ),
        )


def get_history(account_id: str):
    create_database()
    with sqlite3.connect(DATABASE) as db:
        db.row_factory = sqlite3.Row
        rows = db.execute(
            "SELECT * FROM interview_reports WHERE account_id = ? ORDER BY created_at DESC",
            (account_id,),
        ).fetchall()
    return [dict(row) for row in rows]


def delete_session(session_id: str, account_id: str):
    with sqlite3.connect(DATABASE) as db:
        db.execute(
            "DELETE FROM interview_reports WHERE session_id = ? AND account_id = ?",
            (session_id, account_id),
        )
