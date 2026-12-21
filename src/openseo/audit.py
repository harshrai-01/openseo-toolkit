"""Core, bounded technical SEO crawler."""
from __future__ import annotations

import re
from collections import deque
from dataclasses import asdict, dataclass
from urllib.parse import urldefrag, urljoin, urlparse

import requests
from bs4 import BeautifulSoup

DEFAULT_HEADERS = {"User-Agent": "OpenSEO-Toolkit/0.1 (+https://github.com/yourname/openseo-toolkit)"}


@dataclass
class Issue:
    severity: str
    code: str
    message: str
    url: str
    recommendation: str


@dataclass
class PageResult:
    url: str
    status_code: int | None
    title: str
    meta_description: str
    h1_count: int
    canonical: str
    word_count: int
    images: int
    images_missing_alt: int
    internal_links: int
    external_links: int


@dataclass
class AuditResult:
    start_url: str
    pages_crawled: int
    pages: list[PageResult]
    issues: list[Issue]
    robots_txt_found: bool
    sitemap_found: bool

    def to_dict(self):
        return {
            "start_url": self.start_url,
            "pages_crawled": self.pages_crawled,
            "pages": [asdict(p) for p in self.pages],
            "issues": [asdict(i) for i in self.issues],
            "robots_txt_found": self.robots_txt_found,
            "sitemap_found": self.sitemap_found,
        }


def _normalise_url(url: str) -> str:
    url, _ = urldefrag(url)
    parsed = urlparse(url)
    path = parsed.path or "/"
    return parsed._replace(path=path, fragment="").geturl()


def _same_host(a: str, b: str) -> bool:
    return urlparse(a).netloc.lower() == urlparse(b).netloc.lower()


def audit_site(start_url: str, max_pages: int = 25, timeout: int = 12) -> AuditResult:
    """Crawl up to max_pages on the starting host and return SEO findings."""
    if max_pages < 1:
        raise ValueError("max_pages must be at least 1")
    parsed = urlparse(start_url if "://" in start_url else f"https://{start_url}")
    if parsed.scheme not in ("http", "https") or not parsed.netloc:
        raise ValueError("Provide a valid http(s) website URL")
    start_url = _normalise_url(parsed.geturl())
    origin = f"{parsed.scheme}://{parsed.netloc}"
    session = requests.Session()
    session.headers.update(DEFAULT_HEADERS)
    robots_found = sitemap_found = False
    issues: list[Issue] = []
    pages: list[PageResult] = []
    queue = deque([start_url])
    seen: set[str] = set()

    robots_url = urljoin(origin, "/robots.txt")
    try:
        rr = session.get(robots_url, timeout=timeout)
        robots_found = rr.status_code == 200
        if robots_found:
            sitemap_found = "sitemap:" in rr.text.lower()
    except requests.RequestException:
        pass
    if not sitemap_found:
        for candidate in ("/sitemap.xml", "/sitemap_index.xml"):
            try:
                sr = session.get(urljoin(origin, candidate), timeout=timeout)
                if sr.status_code == 200 and ("<urlset" in sr.text.lower() or "<sitemapindex" in sr.text.lower()):
                    sitemap_found = True
                    break
            except requests.RequestException:
                continue

    while queue and len(pages) < max_pages:
        url = queue.popleft()
        if url in seen:
            continue
        seen.add(url)
        try:
            response = session.get(url, timeout=timeout, allow_redirects=True)
            final_url = _normalise_url(response.url)
        except requests.RequestException as exc:
            issues.append(Issue("error", "fetch_error", f"Could not fetch URL: {exc}", url,
                                "Check that the URL is reachable and the server permits crawling."))
            continue

        if response.status_code >= 400:
            issues.append(Issue("error", "http_error", f"HTTP status {response.status_code}", final_url,
                                "Fix the response or redirect the URL to a relevant live page."))
            continue
        content_type = response.headers.get("Content-Type", "").lower()
        if "html" not in content_type and response.text.lstrip()[:20].lower().find("<!doctype") < 0:
            continue

        soup = BeautifulSoup(response.text, "html.parser")
        title = soup.title.get_text(" ", strip=True) if soup.title else ""
        desc_tag = soup.find("meta", attrs={"name": re.compile("^description$", re.IGNORECASE)})
        description = (desc_tag.get("content") or "").strip() if desc_tag else ""
        h1s = soup.find_all("h1")
        canonical_tag = soup.find("link", rel=lambda v: v and "canonical" in v)
        canonical = urljoin(final_url, canonical_tag.get("href", "").strip()) if canonical_tag and canonical_tag.get("href") else ""
        for code, condition, message, recommendation in [
            ("missing_title", not title, "Page has no title tag.", "Add a unique, descriptive title that reflects the page content."),
            ("long_title", len(title) > 60, f"Title is {len(title)} characters (over the 60-character guideline).", "Rewrite the title concisely; treat 50–60 characters as a guideline, not a ranking rule."),
            ("missing_meta_description", not description, "Page has no meta description.", "Add a unique summary that accurately describes the page."),
            ("long_meta_description", len(description) > 160, f"Meta description is {len(description)} characters (over the 160-character guideline).", "Consider shortening it while preserving the page's key value proposition."),
            ("missing_h1", len(h1s) == 0, "Page has no H1 heading.", "Add a clear primary heading describing the page."),
            ("multiple_h1", len(h1s) > 1, f"Page has {len(h1s)} H1 headings.", "Review heading hierarchy and use one clear primary page heading where appropriate."),
            ("missing_canonical", not canonical, "Page has no canonical link element.", "Add a canonical URL when the page needs an explicit preferred URL."),
        ]:
            if condition:
                severity = "warning" if code not in ("missing_title", "missing_h1") else "error"
                issues.append(Issue(severity, code, message, final_url, recommendation))

        text = soup.get_text(" ", strip=True)
        words = len(text.split())
        imgs = soup.find_all("img")
        missing_alt = sum(1 for img in imgs if not (img.get("alt") or "").strip())
        if missing_alt:
            issues.append(Issue("warning", "images_missing_alt", f"{missing_alt} of {len(imgs)} images have no meaningful alt text attribute.",
                                final_url, "Add concise, useful alt text to informative images; use empty alt text for decorative images."))

        internal = external = 0
        for anchor in soup.find_all("a", href=True):
            target = _normalise_url(urljoin(final_url, anchor["href"].strip()))
            if urlparse(target).scheme not in ("http", "https"):
                continue
            if _same_host(origin, target):
                internal += 1
                if target not in seen and len(seen) + len(queue) < max_pages * 4:
                    queue.append(target)
            else:
                external += 1

        pages.append(PageResult(final_url, response.status_code, title, description, len(h1s), canonical,
                                words, len(imgs), missing_alt, internal, external))

    if not robots_found:
        issues.append(Issue("info", "robots_txt_missing", "No accessible robots.txt file was found.",
                            robots_url, "Consider publishing robots.txt to communicate crawl preferences."))
    if not sitemap_found:
        issues.append(Issue("warning", "sitemap_not_detected", "No sitemap was detected at common locations or in robots.txt.",
                            origin, "Publish an XML sitemap and reference it in robots.txt where appropriate."))

    return AuditResult(start_url, len(pages), pages, issues, robots_found, sitemap_found)
