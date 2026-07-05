"""GitHub skill.

Analyzes a public GitHub profile to summarize a person's demonstrated skills,
and suggests portfolio projects that would close the gap to a target role.

Uses the public GitHub REST API. A ``GITHUB_TOKEN`` raises the rate limit but
is optional; without network access the functions return a clear, structured
fallback instead of raising.
"""

from collections import Counter
from typing import List

import httpx

from config import GITHUB_TOKEN

_API = "https://api.github.com"


def _headers() -> dict:
    headers = {"Accept": "application/vnd.github+json"}
    if GITHUB_TOKEN:
        headers["Authorization"] = f"Bearer {GITHUB_TOKEN}"
    return headers


def analyze_github_profile(username: str) -> dict:
    """Analyze a public GitHub profile and summarize demonstrated skills.

    Args:
        username: The GitHub username (handle), without the leading @.

    Returns:
        A dict with the user's top languages, repository/star counts and a few
        notable repositories. On error, returns ``{"available": False, ...}``.
    """
    username = (username or "").strip().lstrip("@")
    if not username:
        return {"available": False, "reason": "no username provided"}

    try:
        with httpx.Client(timeout=15.0, headers=_headers()) as client:
            repos_resp = client.get(
                f"{_API}/users/{username}/repos",
                params={"per_page": 100, "sort": "pushed"},
            )
            if repos_resp.status_code == 404:
                return {"available": False, "reason": f"user '{username}' not found"}
            repos_resp.raise_for_status()
            repos = repos_resp.json()
    except (httpx.HTTPError, ValueError) as exc:
        return {
            "available": False,
            "reason": f"could not reach GitHub ({exc.__class__.__name__})",
            "username": username,
        }

    languages = Counter()
    total_stars = 0
    notable = []
    for repo in repos:
        if repo.get("fork"):
            continue
        lang = repo.get("language")
        if lang:
            languages[lang] += 1
        stars = repo.get("stargazers_count", 0)
        total_stars += stars
        notable.append((stars, repo.get("name"), repo.get("description")))

    notable.sort(reverse=True)
    return {
        "available": True,
        "username": username,
        "public_repos": len(repos),
        "total_stars": total_stars,
        "top_languages": [lang for lang, _ in languages.most_common(5)],
        "notable_repositories": [
            {"name": name, "stars": stars, "description": desc}
            for stars, name, desc in notable[:5]
        ],
    }


def suggest_portfolio_projects(target_role: str, current_skills: List[str]) -> dict:
    """Suggest concrete portfolio projects that demonstrate readiness for a
    target role.

    Args:
        target_role: The role the person is aiming for.
        current_skills: Skills the person already has, to avoid trivial ideas.

    Returns:
        A dict containing a list of project ideas, each with a goal and the
        skills it showcases.
    """
    role = (target_role or "").strip().lower()
    have = {s.strip().lower() for s in (current_skills or [])}

    catalog = {
        "data scientist": [
            ("End-to-end churn prediction", ["Python", "machine learning", "SQL"]),
            ("A/B test analysis writeup", ["statistics", "experiment design"]),
            ("Interactive data dashboard", ["data visualization", "pandas"]),
        ],
        "machine learning engineer": [
            ("Model serving API with monitoring", ["MLOps", "model deployment"]),
            ("Reproducible training pipeline", ["data pipelines", "Docker"]),
            ("Fine-tuned model demo", ["PyTorch", "machine learning"]),
        ],
        "frontend engineer": [
            ("Accessible component library", ["React", "accessibility"]),
            ("Realtime collaborative app", ["TypeScript", "websockets"]),
            ("Performance-optimized landing site", ["HTML/CSS", "responsive design"]),
        ],
        "backend engineer": [
            ("REST/gRPC API with auth + tests", ["API design", "testing"]),
            ("Rate-limited service with Redis", ["databases", "system design"]),
            ("Event-driven worker pipeline", ["cloud fundamentals", "databases"]),
        ],
    }
    ideas = catalog.get(role, [
        ("A portfolio project solving a real problem in the field", ["domain fundamentals"]),
        ("An open-source contribution to a well-known project", ["collaboration"]),
        ("A written case study of something you built", ["communication"]),
    ])

    return {
        "target_role": target_role,
        "projects": [
            {
                "title": title,
                "skills_demonstrated": skills,
                "stretches_you": any(s.lower() not in have for s in skills),
            }
            for title, skills in ideas
        ],
    }
