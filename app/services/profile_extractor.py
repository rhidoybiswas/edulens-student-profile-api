
import re


def extract_profile_data(note: str) -> dict:
    """
    Extract structured student profile information
    from a short natural-language student note.
    """

    text = note.strip()

    result = {
        "skills": [],
        "interests": [],
        "experiences": [],
        "goals": [],
        "deactivated_interests": []
    }

    # 1. Extract skills
    skill_keywords = {
        "python": "Python",
        "javascript": "JavaScript",
        "typescript": "TypeScript",
        "java": "Java",
        "fastapi": "FastAPI",
        "django": "Django",
        "react": "React",
        "sql": "SQL",
        "postgresql": "PostgreSQL",
        "mongodb": "MongoDB",
        "docker": "Docker",
        "node.js": "Node.js"
    }

    for keyword, skill_name in skill_keywords.items():
        pattern = rf"(?<!\w){re.escape(keyword)}(?!\w)"

        if re.search(pattern, text, re.IGNORECASE):
            result["skills"].append(skill_name)

    # 2. Extract experiences
    experience_pattern = (
        r"\b(?:i\s+)?"
        r"(?:built|created|developed|completed|worked on)"
        r"\s+[^,.!?]+"
    )

    experiences = re.findall(
        experience_pattern,
        text,
        re.IGNORECASE
    )

    result["experiences"] = [
        item.strip()[0].upper() + item.strip()[1:]
        for item in experiences
        if item.strip()
    ]

    # 3. Extract deactivated interests
    inactive_pattern = (
        r"\b(?:dropped|left|quit)"
        r"\s+(?:the\s+)?"
        r"([^,.!?]+)"
    )

    inactive_matches = re.findall(
        inactive_pattern,
        text,
        re.IGNORECASE
    )

    result["deactivated_interests"] = [
        item.strip().lower()
        for item in inactive_matches
    ]

    # 4. Extract active interests
    interest_pattern = (
        r"\b(?:interested in|like|love|enjoy)"
        r"\s+([^,.!?]+)"
    )

    interests = re.findall(
        interest_pattern,
        text,
        re.IGNORECASE
    )

    result["interests"] = [
        item.strip().lower()
        for item in interests
    ]

    # 5. Extract career goals
    goal_pattern = (
        r"\b(?:now\s+)?"
        r"(?:want|aim|planning|looking)"
        r"\s+(?:to\s+)?"
        r"(?:a\s+|an\s+|the\s+)?"
        r"([^,.!?]+)"
    )

    goals = re.findall(
        goal_pattern,
        text,
        re.IGNORECASE
    )

    result["goals"] = [
        item.strip().lower()
        for item in goals
    ]

    # 6. Remove duplicates
    for category in result:
        result[category] = list(
            dict.fromkeys(result[category])
        )

    return result
