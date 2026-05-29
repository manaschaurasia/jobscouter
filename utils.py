import re

GMAIL_RE = re.compile(r"[a-zA-Z0-9._%+-]+@gmail\.com", re.IGNORECASE)
GOOGLE_FORM_RE = re.compile(r"https?://(docs\.google\.com/forms|forms\.gle|forms\.google\.com)", re.IGNORECASE)


def extract_emails(text: str) -> list[str]:
    if not text:
        return []
    return re.findall(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}", text)


def has_gmail_contact(text: str) -> bool:
    return bool(GMAIL_RE.search(text or ""))


def has_google_form_link(text: str) -> bool:
    return bool(GOOGLE_FORM_RE.search(text or ""))


def normalize_post(post: dict) -> dict:
    return {
        "id": post.get("id") or post.get("url") or str(hash(post.get("title", ""))),
        "title": post.get("title", "Untitled"),
        "url": post.get("url", ""),
        "source": post.get("source", "unknown"),
        "description": post.get("description", ""),
        "raw": post,
    }


def text_contains_keywords(text: str, keywords: list[str]) -> bool:
    if not text or not keywords:
        return False
    lower_text = text.lower()
    for keyword in keywords:
        if isinstance(keyword, str) and keyword.lower() in lower_text:
            return True
    return False


def all_keywords_present(text: str, keywords: list[str]) -> bool:
    if not text or not keywords:
        return True
    lower_text = text.lower()
    for keyword in keywords:
        if isinstance(keyword, str) and keyword.lower() not in lower_text:
            return False
    return True


def matches_profile(post: dict, profile_config: dict) -> bool:
    if not profile_config or not profile_config.get("enabled", False):
        return True

    text = f"{post['title']} {post['description']} {post['url']}"

    title_keywords = profile_config.get("title_keywords", [])
    if title_keywords and not text_contains_keywords(post["title"], title_keywords):
        return False

    skills = profile_config.get("skills", [])
    if skills:
        if profile_config.get("require_all_skills", False):
            if not all_keywords_present(text, skills):
                return False
        elif not text_contains_keywords(text, skills):
            return False

    industries = profile_config.get("industries", [])
    if industries and not text_contains_keywords(text, industries):
        return False

    return True
