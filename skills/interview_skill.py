"""Interview preparation skill.

Generates role- and level-appropriate interview questions across categories,
plus a lightweight rubric for self-assessing answers.
"""

from typing import List

_BEHAVIORAL = [
    "Tell me about a project you're proud of and your specific contribution.",
    "Describe a time you disagreed with a teammate. How did you resolve it?",
    "Tell me about a time you failed. What did you learn?",
    "How do you prioritize when everything feels urgent?",
]

_TECHNICAL_BY_ROLE = {
    "data scientist": [
        "How would you detect and handle data leakage in a model?",
        "Explain the bias-variance tradeoff with an example.",
        "When would you prefer precision over recall, and vice versa?",
    ],
    "machine learning engineer": [
        "How would you design a low-latency model serving system?",
        "How do you monitor a model in production for drift?",
        "Walk me through deploying a model with zero downtime.",
    ],
    "frontend engineer": [
        "How do you optimize the load performance of a web app?",
        "Explain the browser rendering pipeline.",
        "How do you make a component accessible to screen readers?",
    ],
    "backend engineer": [
        "How would you design a rate limiter?",
        "Explain database indexing and when it hurts performance.",
        "How do you ensure idempotency in a payments API?",
    ],
}

_SYSTEM_DESIGN = [
    "Design a URL shortener.",
    "Design a notification system that scales to millions of users.",
    "Design the backend for a collaborative document editor.",
]


def generate_interview_questions(role: str, level: str = "mid") -> dict:
    """Generate a categorized set of interview questions for a role and level.

    Args:
        role: The target role, e.g. "backend engineer".
        level: One of "junior", "mid", or "senior". Senior adds system design.

    Returns:
        A dict mapping each category to a list of questions.
    """
    role_key = (role or "").strip().lower()
    level = (level or "mid").strip().lower()

    technical = _TECHNICAL_BY_ROLE.get(role_key, [
        f"Explain a core concept every {role or 'professional'} should know.",
        f"Walk me through how you'd approach a typical {role or 'role'} task end to end.",
    ])

    questions = {
        "behavioral": _BEHAVIORAL[: 3 if level == "junior" else 4],
        "technical": technical,
    }
    if level in ("mid", "senior"):
        questions["system_design"] = _SYSTEM_DESIGN[: 1 if level == "mid" else 3]
    return {"role": role, "level": level, "questions": questions}


def answer_rubric(question: str) -> dict:
    """Return a short rubric for self-assessing an answer to a question.

    Args:
        question: The interview question being practiced.

    Returns:
        A dict with the criteria a strong answer should satisfy.
    """
    return {
        "question": question,
        "criteria": [
            "Uses a clear structure (e.g. STAR for behavioral questions).",
            "States assumptions and clarifies scope before diving in.",
            "Explains tradeoffs rather than asserting a single 'right' answer.",
            "Grounds the answer in a concrete example or number.",
            "Ends with the outcome and what was learned.",
        ],
    }
