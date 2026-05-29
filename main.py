import json
import logging
from pathlib import Path

import yaml

from notifier import WhatsAppNotifier
from sources import load_sources
from utils import (
    extract_emails,
    has_gmail_contact,
    has_google_form_link,
    matches_profile,
    normalize_post,
)

logger = logging.getLogger(__name__)


def load_config(path: Path) -> dict:
    if not path.exists():
        raise FileNotFoundError(f"Missing config file: {path}")
    with path.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def load_history(path: Path) -> dict:
    if not path.exists():
        return {}
    with path.open("r", encoding="utf-8") as handle:
        return json.load(handle)


def save_history(path: Path, history: dict):
    with path.open("w", encoding="utf-8") as handle:
        json.dump(history, handle, indent=2)


def filter_posts(posts: list[dict], search_config: dict) -> list[dict]:
    filtered = []
    for raw in posts:
        post = normalize_post(raw)
        text = f"{post['title']}\n{post['description']}\n{post['url']}"

        gmail_match = has_gmail_contact(text)
        form_match = has_google_form_link(text)

        active_filters = []
        if search_config.get("gmail_only"):
            active_filters.append(gmail_match)
        if search_config.get("google_form_only"):
            active_filters.append(form_match)

        if active_filters and not any(active_filters):
            continue

        if search_config.get("include_sources") and post["source"] not in search_config["include_sources"]:
            continue

        profile_config = search_config.get("profile", {})
        if profile_config.get("enabled", False) and not matches_profile(post, profile_config):
            continue

        if gmail_match or form_match:
            post["emails"] = extract_emails(text)
            post["has_google_form"] = form_match

        filtered.append(post)

    return filtered


def build_alert_message(posts: list[dict]) -> str:
    if not posts:
        return "No new matching job posts found today."

    lines = ["New matching job alert(s):"]
    for post in posts:
        lines.append("\n- Title: {title}".format(**post))
        lines.append("  Source: {source}".format(**post))
        lines.append("  URL: {url}".format(**post))
        if post.get("emails"):
            lines.append("  Emails: {emails}".format(**post))
        if post.get("has_google_form"):
            lines.append("  Includes Google Form link")
    return "\n".join(lines)


def main() -> int:
    logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")
    config_path = Path("config.yaml")
    config = load_config(config_path)

    history_path = Path(config.get("storage", {}).get("history_file", "history.json"))
    history = load_history(history_path)

    sources = load_sources(config)
    all_posts = []
    for source in sources:
        try:
            all_posts.extend(source.fetch())
        except Exception as exc:
            logger.exception("Failed to fetch from source %s: %s", source.name, exc)

    matched = filter_posts(all_posts, config.get("search", {}))
    new_posts = [post for post in matched if post["id"] not in history]

    if new_posts:
        alert_text = build_alert_message(new_posts)
        notifier = WhatsAppNotifier(config.get("whatsapp", {}))
        notifier.send_message(alert_text)
        for post in new_posts:
            history[post["id"]] = post
        save_history(history_path, history)
        logger.info("Processed %d new posts.", len(new_posts))
    else:
        logger.info("No new matching posts to alert.")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())
