"""Live job fetching from official career pages (standard library only).

Each fetcher returns a list of job dicts, or raises an error. The caller
(job_openings_collector.py) keeps the manually curated list when a fetch fails,
so the website never goes empty because of a broken scraper.
"""
import html as html_lib
import re
import urllib.request

USER_AGENT = "Mozilla/5.0 (compatible; PSMC-student-project/1.0; educational use)"
TIMEOUT = 25

ASUS_JOBS_URL = "https://ehr.asus.com/campus_recruit/jobs.aspx"
# Categories on the ASUS campus page that are not job openings.
ASUS_SKIP_CATEGORIES = ("獎學金",)


def http_get(url: str) -> str:
    req = urllib.request.Request(url, headers={"User-Agent": USER_AGENT, "Accept-Language": "zh-TW,en;q=0.8"})
    with urllib.request.urlopen(req, timeout=TIMEOUT) as resp:
        raw = resp.read()
        charset = resp.headers.get_content_charset() or "utf-8"
    return raw.decode(charset, errors="replace")


def _text(fragment: str) -> str:
    fragment = re.sub(r"<[^>]+>", " ", fragment)
    return re.sub(r"\s+", " ", html_lib.unescape(fragment)).strip()


def _role_category(title: str) -> str:
    t = title.lower()
    if "pm" in t or "產品經理" in title:
        return "PM"
    if "專案" in title:
        return "PjM"
    if "工程師" in title or "engineer" in t:
        return "Engineer"
    if "專員" in title:
        return "Specialist"
    return "Staff"


def fetch_asus() -> list[dict]:
    """ASUS campus-recruit page: category headings (h3) followed by job headings (h5)."""
    page = http_get(ASUS_JOBS_URL)
    jobs, category, seen = [], "", set()
    for m in re.finditer(r"<h([1-6])[^>]*>(.*?)</h\1>", page, re.S | re.I):
        level, title = int(m.group(1)), _text(m.group(2))
        if not title:
            continue
        if level in (2, 3):
            category = title
            continue
        if level in (4, 5) and category and not any(s in category for s in ASUS_SKIP_CATEGORIES):
            if title in seen or len(title) > 80:
                continue
            seen.add(title)
            jobs.append({
                "title_zh": title,
                "category_zh": category,
                "role_category": _role_category(title),
                "source_url": ASUS_JOBS_URL,
            })
    return jobs


def diagnose(name: str, url: str) -> None:
    """Print a short look at a page so a parser can be written from the Actions log."""
    try:
        page = http_get(url)
        heads = [_text(m.group(2)) for m in re.finditer(r"<h([1-6])[^>]*>(.*?)</h\1>", page, re.S | re.I)]
        scripts = re.findall(r'(?:src|href)=["\']([^"\']+\.(?:json|aspx|ashx|php)[^"\']*)["\']', page, re.I)
        print(f"[diag] {name}: {len(page)} bytes, {len(heads)} headings, sample={heads[:12]}")
        print(f"[diag] {name}: candidate endpoints={scripts[:15]}")
    except Exception as error:  # noqa: BLE001
        print(f"[diag] {name}: fetch failed: {error}")
