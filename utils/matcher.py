"""Fast, dependency-light resume/job-description skill matching."""
import re
from typing import List, Tuple


TECH_SKILLS = {
    "python", "java", "javascript", "typescript", "c++", "c#", "c",
    "html", "css", "react", "angular", "vue", "svelte", "next.js", "node.js",
    "sql", "postgresql", "mysql", "mongodb", "redis", "elasticsearch",
    "aws", "azure", "gcp", "docker", "kubernetes", "terraform", "jenkins",
    "git", "github", "gitlab", "linux", "windows", "macos",
    "pandas", "numpy", "scipy", "matplotlib", "seaborn", "scikit-learn",
    "tensorflow", "pytorch", "keras", "nlp", "machine learning", "deep learning",
    "fastapi", "flask", "django", "rest api", "graphql",
    "power bi", "tableau", "excel", "google sheets",
}

SOFT_SKILLS = {
    "communication", "teamwork", "leadership", "problem solving",
    "time management", "adaptability", "creativity", "critical thinking",
    "collaboration", "public speaking", "negotiation",
}


def _normalize(text: str) -> str:
    """Normalize case and whitespace while preserving symbols in skills like C++."""
    return re.sub(r"\\s+", " ", (text or "").casefold()).strip()


def _contains_skill(text: str, skill: str) -> bool:
    # Alphanumeric lookarounds prevent matching 'java' inside 'javascript',
    # while allowing punctuation-bearing names such as C++, C#, and Node.js.
    if skill.casefold() == "c":
        return re.search(r"(?<![a-z0-9])c(?![a-z0-9+#])", text) is not None
    pattern = rf"(?<![a-z0-9]){re.escape(skill.casefold())}(?![a-z0-9])"
    return re.search(pattern, text) is not None


def _find_skills(text: str) -> Tuple[List[str], List[str]]:
    lowered = _normalize(text)
    tech_found = [s for s in sorted(TECH_SKILLS, key=len, reverse=True) if _contains_skill(lowered, s)]
    soft_found = [s for s in sorted(SOFT_SKILLS, key=len, reverse=True) if _contains_skill(lowered, s)]
    return tech_found, soft_found


def get_match_score(resume_text: str, jd_text: str) -> int:
    """Return a transparent 0-100 heuristic match score (not an ATS guarantee)."""
    if not (jd_text or "").strip():
        return 0

    resume_tech, resume_soft = _find_skills(resume_text or "")
    jd_tech, jd_soft = _find_skills(jd_text or "")
    score = 0

    # Technical coverage: up to 60 points.
    if jd_tech:
        score += round(len(set(resume_tech) & set(jd_tech)) / len(jd_tech) * 60)

    # Soft-skill coverage: up to 20 points.
    if jd_soft:
        score += round(len(set(resume_soft) & set(jd_soft)) / len(jd_soft) * 20)

    # Resume completeness: up to 20 points.
    resume_lower = _normalize(resume_text or "")
    if any(term in resume_lower for term in ("experience", "projects", "education", "work history")):
        score += 10
    if len(resume_text or "") >= 400:
        score += 10

    return max(0, min(100, int(score)))


def get_skill_gap(resume_text: str, jd_text: str) -> Tuple[List[str], List[str], List[str]]:
    """Return matched, missing, and additional skills."""
    resume_tech, resume_soft = _find_skills(resume_text or "")
    jd_tech, jd_soft = _find_skills(jd_text or "")

    resume_all = set(resume_tech + resume_soft)
    jd_all = set(jd_tech + jd_soft)

    return sorted(resume_all & jd_all), sorted(jd_all - resume_all), sorted(resume_all - jd_all)


def safe_skill_gap(resume_text: str, jd_text: str) -> Tuple[List[str], List[str], List[str]]:
    return get_skill_gap(resume_text, jd_text)


def format_skills(skills: List[str]) -> str:
    return ", ".join(skills) if skills else "None"
