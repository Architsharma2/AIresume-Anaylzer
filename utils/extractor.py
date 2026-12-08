import re


def extract_basic_info(text: str) -> dict:
    """Extract contact info from resume text. No external models required."""
    info = {
        "name": None,
        "email": None,
        "phone": None,
        "location": None,
    }

    if not text or not text.strip():
        return info

    # Email
    email_match = re.search(
        r"[a-zA-Z0-9._%+\-]+@[a-zA-Z0-9.\-]+\.[a-zA-Z]{2,}", text
    )
    if email_match:
        info["email"] = email_match.group(0)

    # Phone
    phone_patterns = [
        r"\+?\d{1,3}[-.\s]?\(?\d{1,4}\)?[-.\s]?\d{1,4}[-.\s]?\d{4,9}",
        r"\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}",
        r"\d{3}[-.\s]?\d{3}[-.\s]?\d{4}",
    ]
    for pattern in phone_patterns:
        m = re.search(pattern, text)
        if m:
            digits = re.sub(r'[^\d+]', '', m.group(0))
            if len(digits.replace("+", "")) >= 10:
                info["phone"] = digits
                break

    # Name
    skip_words = {
        "resume", "curriculum vitae", "cv", "profile", "objective",
        "summary", "contact", "about me",
    }
    for line in text.splitlines():
        line = line.strip()
        if not line or len(line) > 60:
            continue
        if re.search(r'[@\d]', line):
            continue
        if line.lower().strip(": ") in skip_words:
            continue
        if 1 <= len(line.split()) <= 5:
            info["name"] = line
            break

    # Location
    location_match = re.search(
        r'\b([A-Z][a-z]+(?:\s+[A-Z][a-z]+)?),\s*([A-Z]{2}\b|[A-Z][a-z]+(?:\s[A-Z][a-z]+)?)',
        text,
    )
    if location_match:
        info["location"] = location_match.group(0)

    return info