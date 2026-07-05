"""Career knowledge skill.

Provides target-role skill requirements, adjacent roles, and rough job-market
signals. Backed by a small built-in knowledge base so it works offline; treat
the figures as indicative rather than authoritative.
"""

from typing import Dict, List

# A compact, illustrative knowledge base. Extend freely or swap for a live
# labour-market API behind the same function signatures.
_ROLE_KB: Dict[str, Dict] = {
    "data scientist": {
        "core_skills": [
            "Python", "SQL", "statistics", "machine learning",
            "data visualization", "experiment design",
        ],
        "tools": ["pandas", "scikit-learn", "Jupyter", "PyTorch", "dbt"],
        "adjacent_roles": ["machine learning engineer", "data analyst", "ML researcher"],
        "demand": "high",
        "typical_salary_usd": [95000, 165000],
    },
    "machine learning engineer": {
        "core_skills": [
            "Python", "machine learning", "MLOps", "distributed systems",
            "model deployment", "data pipelines",
        ],
        "tools": ["PyTorch", "TensorFlow", "Docker", "Kubernetes", "MLflow"],
        "adjacent_roles": ["data scientist", "backend engineer", "platform engineer"],
        "demand": "very high",
        "typical_salary_usd": [110000, 190000],
    },
    "frontend engineer": {
        "core_skills": [
            "JavaScript", "TypeScript", "HTML/CSS", "React",
            "accessibility", "responsive design",
        ],
        "tools": ["React", "Next.js", "Vite", "Tailwind", "Jest"],
        "adjacent_roles": ["full-stack engineer", "UI engineer", "web developer"],
        "demand": "high",
        "typical_salary_usd": [80000, 150000],
    },
    "backend engineer": {
        "core_skills": [
            "a server language (Python/Go/Java)", "databases", "API design",
            "system design", "testing", "cloud fundamentals",
        ],
        "tools": ["PostgreSQL", "Redis", "Docker", "gRPC", "Kubernetes"],
        "adjacent_roles": ["full-stack engineer", "platform engineer", "data engineer"],
        "demand": "very high",
        "typical_salary_usd": [90000, 175000],
    },
    "product manager": {
        "core_skills": [
            "product discovery", "roadmapping", "user research",
            "data analysis", "stakeholder communication", "prioritization",
        ],
        "tools": ["Figma", "Amplitude", "Jira", "SQL", "Notion"],
        "adjacent_roles": ["program manager", "product designer", "business analyst"],
        "demand": "moderate",
        "typical_salary_usd": [100000, 180000],
    },
}

_DEFAULT_ROLE = {
    "core_skills": [
        "fundamentals of the domain", "communication", "problem solving",
        "relevant tooling", "a portfolio of practical projects",
    ],
    "tools": [],
    "adjacent_roles": [],
    "demand": "unknown",
    "typical_salary_usd": [0, 0],
}


def get_role_requirements(role: str) -> dict:
    """Return the core skills, common tools, adjacent roles and market signals
    for a target career role.

    Args:
        role: The target job title, e.g. "data scientist".

    Returns:
        A dict describing the role's requirements and market demand.
    """
    key = (role or "").strip().lower()
    data = _ROLE_KB.get(key, _DEFAULT_ROLE)
    return {"role": role, **data, "known_role": key in _ROLE_KB}


def compare_skills(current_skills: List[str], target_role: str) -> dict:
    """Compare a person's current skills against a target role and return the
    gaps and the strengths.

    Args:
        current_skills: Skills the person already has.
        target_role: The role they are aiming for.

    Returns:
        A dict with ``have``, ``missing`` and ``priority`` skill lists.
    """
    req = get_role_requirements(target_role)
    required = req["core_skills"]
    have_lower = {s.strip().lower() for s in current_skills}

    have = [s for s in required if s.lower() in have_lower]
    missing = [s for s in required if s.lower() not in have_lower]
    return {
        "target_role": target_role,
        "have": have,
        "missing": missing,
        "priority": missing[:3],
        "market_demand": req["demand"],
    }


def list_known_roles() -> dict:
    """List the roles for which detailed requirements are available."""
    return {"roles": sorted(_ROLE_KB.keys())}
