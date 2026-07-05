"""Career progression mapping skill."""

_PROGRESSION_MAP = {
    "data scientist": ["Senior Data Scientist", "Principal Data Scientist", "Chief Data Officer"],
    "machine learning engineer": ["Senior ML Engineer", "AI Architect", "AI Research Lead"],
    "frontend engineer": ["Senior Frontend Engineer", "Frontend Architect", "VP of Engineering"],
    "backend engineer": ["Senior Backend Engineer", "System Architect", "CTO"],
    "product manager": ["Senior Product Manager", "Director of Product", "Chief Product Officer"],
}

def get_progression_path(target_role: str) -> dict:
    """Return a typical long-term career path for a specific role.

    Args:
        target_role: The role to map progression for (e.g. "backend engineer").
    """
    role_key = (target_role or "").strip().lower()
    
    # Find best match in map or return generic path
    path = _PROGRESSION_MAP.get(role_key)
    
    if not path:
        # Fallback for unknown roles
        path = [
            f"Senior {target_role}",
            f"Lead {target_role} / Staff Engineer",
            "Principal Architect / Engineering Manager"
        ]
        
    return {
        "role": target_role,
        "path": path,
        "milestones": [
            "Mastery of core technical stack",
            "Lead a high-impact cross-functional project",
            "Strategic technical decision making and mentorship"
        ]
    }