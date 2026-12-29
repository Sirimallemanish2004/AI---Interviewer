import json
import re
from io import BytesIO

from groq import Groq
from pypdf import PdfReader
from pypdf.errors import PdfReadError

from utils import env


def extract_pdf_text(data: bytes) -> tuple[str, bool]:
    if not data:
        raise ValueError("The PDF is empty.")
    try:
        reader = PdfReader(BytesIO(data))
        text = "\n".join(page.extract_text() or "" for page in reader.pages)
    except (PdfReadError, Exception) as exc:
        raise ValueError("The PDF is corrupted or password-protected.") from exc
    text = re.sub(r"[^\S\r\n]+", " ", text)
    text = re.sub(r"\n{3,}", "\n\n", text).strip()
    if len(text) < 100:
        raise ValueError("No usable text was found. Scanned PDFs are not supported by the MVP.")
    limit = 12000
    return text[:limit], len(text) > limit


class GroqInterviewAssistant:
    def __init__(self):
        api_key = env("GROQ_API_KEY", "")
        self.model = env("GROQ_MODEL", "openai/gpt-oss-20b")
        self.client = Groq(api_key=api_key) if api_key else None

    def generate_json(self, system_prompt: str, user_prompt: str) -> dict:
        if not self.client:
            raise RuntimeError("Groq is not configured.")
        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": user_prompt + "\n\nReturn only valid JSON."},
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)
        except Exception:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": "Repair the previous output. Return only valid JSON."},
                ],
                temperature=0,
                response_format={"type": "json_object"},
            )
            return json.loads(response.choices[0].message.content)

    def parse_resume(self, resume_text: str) -> dict:
        system = (
            "Extract a structured resume profile using only facts explicitly present. "
            "Return JSON with skills, education, projects, experience, certifications, and uncertainties arrays. "
            "Never infer age, gender, caste, religion, health, or other sensitive traits."
        )
        try:
            return self.generate_json(system, "Resume text:\n" + resume_text[:12000])
        except Exception:
            skills = list(dict.fromkeys(re.findall(
                r"\b(?:Python|Java|JavaScript|SQL|FastAPI|React|Docker|AWS|Machine Learning|Data)\b",
                resume_text,
                re.I,
            )))
            return {
                "skills": [skill.title() for skill in skills],
                "education": [],
                "projects": [],
                "experience": [],
                "certifications": [],
                "uncertainties": ["Groq is unavailable; this fallback profile is limited."],
            }

    def generate_questions(self, role: str, experience: str, focus: str, profile: dict) -> list[dict]:
        system = (
            "Create exactly six interview questions for the target role and candidate level. "
            "Mix 2 technical, 2 resume/project, 1 problem-solving, and 1 behavioural question. "
            "Return JSON with a questions array; each item needs id, category, difficulty, question_text, and evaluation_criteria."
        )
        user = json.dumps({
            "target_role": role,
            "experience_level": experience,
            "interview_focus": focus,
            "resume_profile": profile,
        })
        try:
            data = self.generate_json(system, user)
            questions = data["questions"]
            if not isinstance(questions, list) or len(questions) != 6:
                raise ValueError("Invalid question plan.")
            for index, question in enumerate(questions, start=1):
                question["id"] = f"Q{index}"
            return questions
        except Exception:
            projects = profile.get("projects") or ["a project from your resume"]
            skills = profile.get("skills") or ["your core technical skills"]
            project = projects[0]
            skill = skills[0]
            return [
                {"id": "Q1", "category": "technical", "difficulty": "medium", "question_text": f"Explain a core concept you use in {role} work.", "evaluation_criteria": ["Accuracy", "Relevance", "Example"]},
                {"id": "Q2", "category": "technical", "difficulty": "medium", "question_text": f"What tools or methods would you use for a typical {role} task?", "evaluation_criteria": ["Tool knowledge", "Reasoning", "Trade-offs"]},
                {"id": "Q3", "category": "resume_project", "difficulty": "medium", "question_text": f"Describe {project} and your specific contribution.", "evaluation_criteria": ["Ownership", "Technical depth", "Outcome"]},
                {"id": "Q4", "category": "resume_project", "difficulty": "medium", "question_text": f"How did {skill} contribute to a result in your experience?", "evaluation_criteria": ["Evidence", "Clarity", "Impact"]},
                {"id": "Q5", "category": "problem_solving", "difficulty": "medium", "question_text": f"How would you investigate and solve a realistic problem in a {role} role?", "evaluation_criteria": ["Process", "Reasoning", "Validation"]},
                {"id": "Q6", "category": "behavioural", "difficulty": "easy", "question_text": "Tell me about a time you received difficult feedback and how you responded.", "evaluation_criteria": ["Situation", "Response", "Learning"]},
            ]

    def evaluate_answer(self, question: dict, answer: str) -> dict:
        system = (
            "Evaluate a candidate answer using 0–5 scores. Return JSON with score, strengths, gaps, evidence, "
            "improvement_suggestion, confidence, and dimension_scores. Score content, not identity or appearance."
        )
        try:
            data = self.generate_json(system, json.dumps({"question": question, "answer": answer}))
            data.setdefault("evidence", [])
            data.setdefault("dimension_scores", {})
            data.setdefault("strengths", [])
            data.setdefault("gaps", [])
            data.setdefault("confidence", "medium")
            data.setdefault("improvement_suggestion", "Use a more structured answer with a concrete example.")
            data["score"] = max(0, min(5, int(data["score"])))
            return data
        except Exception:
            length_score = 5 if len(answer) >= 300 else 4 if len(answer) >= 150 else 3 if len(answer) >= 60 else 2
            aliases = {
                "technical": "technical_knowledge",
                "resume_project": "resume_project_understanding",
                "problem_solving": "problem_solving",
                "behavioural": "behavioural_judgement",
            }
            category = aliases.get(question["category"], "communication")
            return {
                "score": length_score,
                "strengths": ["You provided a direct response."],
                "gaps": ["Add a concrete example and explain your reasoning in more detail."],
                "evidence": [answer[:160]],
                "improvement_suggestion": "Use a situation-action-result structure and include measurable outcomes.",
                "confidence": "low",
                "dimension_scores": {category: length_score},
            }
