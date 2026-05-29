import json
import logging
from abc import ABC, abstractmethod
from urllib.parse import urljoin

import requests
from bs4 import BeautifulSoup

logger = logging.getLogger(__name__)
USER_AGENT = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/122.0 Safari/537.36"
HEADERS = {
    "User-Agent": USER_AGENT,
    "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8",
    "Accept-Language": "en-US,en;q=0.9",
    "Accept-Encoding": "gzip, deflate, br",
    "Connection": "keep-alive",
    "Referer": "https://www.google.com/",
}


def safe_text(node):
    return node.get_text(strip=True) if node else ""


def fetch_html(url: str) -> BeautifulSoup:
    response = requests.get(url, headers=HEADERS, timeout=20)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


class JobSource(ABC):
    def __init__(self, config: dict):
        self.name = config.get("name")
        self.config = config

    @abstractmethod
    def fetch(self) -> list[dict]:
        raise NotImplementedError


class ExampleSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("ExampleSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from example source: %s", url)
        soup = fetch_html(url)

        items = []
        for link in soup.select("a")[:5]:
            text = link.get_text(strip=True)
            href = link.get("href")
            if not href:
                continue
            items.append({
                "id": href,
                "title": text or "Job posting",
                "url": urljoin(url, href),
                "source": self.name,
                "description": f"Link found on {url}",
            })

        return items


class NaukriSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("NaukriSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from Naukri: %s", url)
        soup = fetch_html(url)
        items = []

        for card in soup.select("article.jobTuple, div.jobTuple")[:80]:
            title_link = card.select_one("a.title") or card.select_one("a[href*='jobs']")
            if not title_link:
                continue

            href = title_link.get("href")
            if not href:
                continue
            href = urljoin(url, href)
            title = title_link.get_text(strip=True)
            company = safe_text(card.select_one(".companyInfo .company, .company a, .company"))
            location = safe_text(card.select_one(".location, .loc"))
            description = safe_text(card.select_one(".job-description, .description, .details"))
            summary = " ".join(filter(None, [company, location, description])).strip()

            items.append({
                "id": href,
                "title": title,
                "url": href,
                "source": self.name,
                "description": summary,
            })

        return items


class IndeedSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("IndeedSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from Indeed: %s", url)
        soup = fetch_html(url)
        items = []

        for card in soup.select("a.tapItem, div.job_seen_beacon, div.row")[:80]:
            title_link = card.select_one("h2.jobTitle a, a.jcs-JobTitle, a[data-jk]")
            if not title_link:
                title_link = card.select_one("a[href*='/rc/clk']")
            if not title_link:
                continue

            href = title_link.get("href")
            if not href:
                continue
            href = urljoin(url, href)
            title = title_link.get_text(strip=True)
            company = safe_text(card.select_one("span.companyName, .companyName"))
            location = safe_text(card.select_one("div.companyLocation, .companyLocation"))
            description = safe_text(card.select_one("div.job-snippet, .job-snippet"))
            summary = " ".join(filter(None, [company, location, description])).strip()

            items.append({
                "id": href,
                "title": title,
                "url": href,
                "source": self.name,
                "description": summary,
            })

        return items


class XJobsSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("XJobsSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from X Jobs: %s", url)
        soup = fetch_html(url)
        items = []
        seen = set()

        for link in soup.select("a[href*='/jobs/'], a[href*='/i/jobs/'], a[href*='search?q=jobs']"):
            href = link.get("href")
            if not href:
                continue
            href = urljoin(url, href)
            if href in seen:
                continue
            seen.add(href)
            title = link.get_text(strip=True) or safe_text(link.select_one("span"))
            if not title:
                continue
            items.append({
                "id": href,
                "title": title,
                "url": href,
                "source": self.name,
                "description": safe_text(link.parent.select_one("div, span")) if link.parent else "",
            })

        return items


class GenericHTMLSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("GenericHTMLSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from generic HTML source: %s", url)
        soup = fetch_html(url)

        selector = self.config.get("posting_selector", "a")
        title_selector = self.config.get("title_selector")
        description_selector = self.config.get("description_selector")
        url_attr = self.config.get("url_attr", "href")
        max_items = self.config.get("max_items", 100)

        items = []
        for element in soup.select(selector)[:max_items]:
            href = element.get(url_attr) or element.get("href")
            if not href:
                continue
            href = urljoin(url, href)
            title = None
            if title_selector:
                title_node = element.select_one(title_selector)
                title = title_node.get_text(strip=True) if title_node else None
            if not title:
                title = element.get_text(strip=True)
            if not title:
                title = self.config.get("default_title", "Job posting")

            description = ""
            if description_selector:
                desc_node = element.select_one(description_selector)
                description = desc_node.get_text(strip=True) if desc_node else ""

            items.append({
                "id": href,
                "title": title,
                "url": href,
                "source": self.name,
                "description": description,
            })

        return items


class RSSSource(JobSource):
    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("RSSSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from RSS source: %s", url)
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, "xml")

        items = []
        for entry in soup.find_all("item")[:50]:
            link = entry.find("link")
            title = entry.find("title")
            description = entry.find("description")
            url_value = link.get_text(strip=True) if link else None
            if not url_value:
                continue
            items.append({
                "id": url_value,
                "title": title.get_text(strip=True) if title else "Job posting",
                "url": url_value,
                "source": self.name,
                "description": description.get_text(strip=True) if description else "",
            })

        return items


class JSONSource(JobSource):
    def _extract_value(self, obj: dict, path: str):
        value = obj
        for part in path.split("."):
            if isinstance(value, dict) and part in value:
                value = value[part]
            else:
                return None
        return value

    def fetch(self) -> list[dict]:
        url = self.config.get("url")
        if not url:
            logger.warning("JSONSource %s has no URL configured.", self.name)
            return []

        logger.info("Fetching jobs from JSON API source: %s", url)
        response = requests.get(url, headers=HEADERS, timeout=20)
        response.raise_for_status()
        payload = response.json()

        item_path = self.config.get("item_path", "")
        items_node = payload
        if item_path:
            for segment in item_path.split("."):
                if isinstance(items_node, dict):
                    items_node = items_node.get(segment, [])
                else:
                    items_node = []
                    break

        if not isinstance(items_node, list):
            logger.warning("JSONSource %s item_path did not resolve to a list.", self.name)
            return []

        items = []
        for raw in items_node[:100]:
            if not isinstance(raw, dict):
                continue
            url_value = self._extract_value(raw, self.config.get("url_field", "url"))
            if not url_value:
                continue

            items.append({
                "id": self._extract_value(raw, self.config.get("id_field", "id")) or url_value,
                "title": self._extract_value(raw, self.config.get("title_field", "title")) or "Job posting",
                "url": url_value,
                "source": self.name,
                "description": self._extract_value(raw, self.config.get("description_field", "description")) or "",
            })

        return items


SOURCE_CLASSES = {
    "example": ExampleSource,
    "naukri": NaukriSource,
    "indeed": IndeedSource,
    "x_jobs": XJobsSource,
    "generic_html": GenericHTMLSource,
    "rss": RSSSource,
    "json_api": JSONSource,
}


def build_source(config: dict) -> JobSource | None:
    source_type = config.get("type")
    cls = SOURCE_CLASSES.get(source_type)
    if not cls:
        logger.warning("Unknown source type %s for source %s", source_type, config.get("name"))
        return None
    return cls(config)


def load_sources(config: dict) -> list[JobSource]:
    sources = []
    for entry in config.get("sources", []):
        if not entry.get("enabled", True):
            continue
        source = build_source(entry)
        if source:
            sources.append(source)
    return sources
