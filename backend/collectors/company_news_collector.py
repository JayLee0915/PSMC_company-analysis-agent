"""
Company Analysis Agent - Daily Company News Collector (PRD F5 & Section 10)
Run from project root:
    python backend/collectors/company_news_collector.py

Outputs:
    data/processed/company_news.json
    frontend/public/data/company_news.json (synced if frontend folder exists)
    data/snapshots/news/company_news_YYYY-MM-DD.json (30-day rolling retention)
"""

from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import json
from pathlib import Path
import re
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[2]
PROCESSED_OUTPUT = ROOT / "data" / "processed" / "company_news.json"
FRONTEND_OUTPUT = ROOT / "frontend" / "public" / "data" / "company_news.json"
SNAPSHOT_DIR = ROOT / "data" / "snapshots" / "news"

COMPANIES = [
    {
        "company_code": "2377",
        "company_en": "MSI (Micro-Star International)",
        "company_zh": "微星科技 (MSI)",
        "is_target": True,
        "query": "MSI 微星科技",
    },
    {
        "company_code": "2376",
        "company_en": "GIGABYTE Technology",
        "company_zh": "技嘉科技 (GIGABYTE)",
        "is_target": False,
        "query": "GIGABYTE 技嘉科技",
    },
    {
        "company_code": "2357",
        "company_en": "ASUSTeK Computer (ASUS)",
        "company_zh": "華碩電腦 (ASUS)",
        "is_target": False,
        "query": "ASUS 華碩電腦",
    },
]

DATE_PATTERN = re.compile(r"(\d{4}-\d{2}-\d{2})")


def extract_snapshot_date(file_path: Path) -> str | None:
    match = DATE_PATTERN.search(file_path.stem)
    return match.group(1) if match else None


def prune_old_snapshots(snapshot_dir: Path, keep_days: int = 30, reference_dt: datetime | None = None) -> None:
    if not snapshot_dir.exists():
        return
    ref = reference_dt or datetime.now(timezone.utc)
    cutoff = ref - timedelta(days=keep_days)
    for file_path in snapshot_dir.glob("company_news_*.json"):
        date_str = extract_snapshot_date(file_path)
        if not date_str:
            continue
        try:
            file_dt = datetime.strptime(date_str, "%Y-%m-%d").replace(tzinfo=timezone.utc)
            if file_dt < cutoff:
                file_path.unlink()
        except ValueError:
            continue


def list_snapshot_dates(snapshot_dir: Path) -> list[str]:
    if not snapshot_dir.exists():
        return []
    dates = set()
    for file_path in snapshot_dir.glob("company_news_*.json"):
        d = extract_snapshot_date(file_path)
        if d:
            dates.add(d)
    return sorted(dates, reverse=True)


def load_previous_snapshot(snapshot_dir: Path, current_date_str: str) -> tuple[str | None, dict | None]:
    if not snapshot_dir.exists():
        return None, None

    candidates = []
    for file_path in snapshot_dir.glob("company_news_*.json"):
        date_str = extract_snapshot_date(file_path)
        if not date_str or date_str >= current_date_str:
            continue
        candidates.append((date_str, file_path))

    if not candidates:
        return None, None

    candidates.sort(key=lambda item: item[0], reverse=True)
    prev_date, prev_path = candidates[0]
    try:
        prev_data = json.loads(prev_path.read_text(encoding="utf-8"))
        return prev_date, prev_data
    except (OSError, json.JSONDecodeError):
        return prev_date, None


def parse_pub_date(raw_pub_date: str | None, fallback_date: str) -> str:
    if not raw_pub_date:
        return fallback_date
    try:
        dt = parsedate_to_datetime(raw_pub_date)
        if dt.tzinfo is None:
            dt = dt.replace(tzinfo=timezone.utc)
        return dt.astimezone(timezone.utc).strftime("%Y-%m-%d")
    except (TypeError, ValueError):
        match = DATE_PATTERN.search(raw_pub_date)
        return match.group(1) if match else fallback_date


def clean_html_text(text: str) -> str:
    no_tags = re.sub(r"<[^>]+>", " ", text or "")
    return re.sub(r"\s+", " ", no_tags).strip()


def fetch_company_rss_items(comp: dict, today_str: str, limit_per_company: int = 3) -> tuple[list[dict], dict]:
    encoded_q = urllib.parse.quote(comp["query"])
    rss_url = f"https://news.google.com/rss/search?q={encoded_q}&hl=zh-TW&gl=TW&ceid=TW:zh-Hant"
    req = urllib.request.Request(
        rss_url,
        headers={
            "User-Agent": "Mozilla/5.0 (compatible; CompanyAnalysisAgent/1.0)",
        },
    )

    try:
        with urllib.request.urlopen(req, timeout=10) as resp:
            xml_bytes = resp.read()
        root = ET.fromstring(xml_bytes)
        channel = root.find("channel")
        if channel is None:
            raise ValueError("Missing channel in RSS XML")

        items = []
        for idx, item_el in enumerate(channel.findall("item")):
            if len(items) >= limit_per_company:
                break
            raw_title = (item_el.findtext("title") or "").strip()
            link = (item_el.findtext("link") or "").strip()
            pub_date_raw = (item_el.findtext("pubDate") or "").strip()
            source_el = item_el.find("source")
            source_name = (source_el.text or "").strip() if source_el is not None and source_el.text else "Google News RSS"
            source_url = (source_el.attrib.get("url") or "").strip() if source_el is not None else link

            if not raw_title or not link:
                continue

            # Strip trailing " - Source Name" if present in RSS title
            title_clean = raw_title
            if " - " in raw_title:
                maybe_title, maybe_src = raw_title.rsplit(" - ", 1)
                if maybe_title.strip():
                    title_clean = maybe_title.strip()
                    if source_name == "Google News RSS" and maybe_src.strip():
                        source_name = maybe_src.strip()

            published_date = parse_pub_date(pub_date_raw, today_str)
            summary_text = clean_html_text(raw_title)

            items.append(
                {
                    "id": f"NEWS-{comp['company_code']}-{today_str}-{idx + 1}",
                    "company_code": comp["company_code"],
                    "company_en": comp["company_en"],
                    "company_zh": comp["company_zh"],
                    "title_en": title_clean,
                    "title_zh": title_clean,
                    "summary_en": f"Public news headline tracked for {comp['company_en']} ({published_date}).",
                    "summary_zh": f"追蹤 {comp['company_zh']} 公開新聞標題（{published_date}）。{summary_text}",
                    "published_date": published_date,
                    "date_found": today_str,
                    "source_name": source_name,
                    "source_type": "Media / third party",
                    "data_quality": "Verified",
                    "source_url": link,
                    "source_portal_url": source_url or link,
                }
            )

        status_entry = {
            "company_code": comp["company_code"],
            "company_en": comp["company_en"],
            "company_zh": comp["company_zh"],
            "status": "available" if items else "unavailable",
            "items_fetched": len(items),
            "source_name": "Google News RSS (TW)",
            "source_url": rss_url,
            "source_type": "Media / third party",
            "note_en": "Fetched from public RSS feed; headlines and links only without full-text republication." if items else "No items returned from RSS feed.",
            "note_zh": "自公開 RSS 摘要擷取；僅保存標題、日期與來源連結，不轉載全文。" if items else "RSS 摘要未回傳新聞項目。",
        }
        return items, status_entry
    except Exception as exc:
        status_entry = {
            "company_code": comp["company_code"],
            "company_en": comp["company_en"],
            "company_zh": comp["company_zh"],
            "status": "unavailable",
            "items_fetched": 0,
            "source_name": "Google News RSS (TW)",
            "source_url": rss_url,
            "source_type": "Media / third party",
            "note_en": f"Feed unavailable during run ({type(exc).__name__}); marked Unavailable per PRD transparency rules.",
            "note_zh": f"本次擷取無法取得公開摘要（{type(exc).__name__}）；依 PRD 規範標示為查無資料。",
        }
        return [], status_entry


def news_identity_key(item: dict) -> str:
    title = str(item.get("title_zh") or item.get("title_en") or "").strip().lower()
    comp = str(item.get("company_code") or "").strip()
    url = str(item.get("source_url") or "").strip().lower()
    return f"{comp}|{title}|{url}"


def build_comparison(current_items: list[dict], prev_date: str | None, prev_data: dict | None) -> dict:
    if not prev_date or not prev_data:
        return {
            "previous_snapshot_date": "Unavailable",
            "newly_added_count": len(current_items),
            "unchanged_count": 0,
            "note_en": "Initial news snapshot created. Next runs compare against the previous snapshot to count newly added items.",
            "note_zh": "已建立首批新聞快照；後續執行將與前次快照比對並計算新增新聞數。",
        }

    prev_items = prev_data.get("items") or []
    prev_keys = {news_identity_key(it) for it in prev_items}
    newly_added = [it for it in current_items if news_identity_key(it) not in prev_keys]
    unchanged = [it for it in current_items if news_identity_key(it) in prev_keys]

    return {
        "previous_snapshot_date": prev_date,
        "newly_added_count": len(newly_added),
        "unchanged_count": len(unchanged),
        "note_en": f"Compared against news snapshot from {prev_date}.",
        "note_zh": f"已與 {prev_date} 新聞快照完成比對。",
    }


def build_payload(now_dt: datetime, snapshot_dir: Path = SNAPSHOT_DIR) -> dict:
    now_iso = now_dt.isoformat()
    today_str = now_dt.strftime("%Y-%m-%d")

    all_items = []
    seen_keys = set()
    feed_statuses = []

    for comp in COMPANIES:
        fetched_items, status_entry = fetch_company_rss_items(comp, today_str, limit_per_company=3)
        feed_statuses.append(status_entry)
        for it in fetched_items:
            k = news_identity_key(it)
            if k not in seen_keys:
                seen_keys.add(k)
                all_items.append(it)

    all_items.sort(key=lambda x: (x.get("published_date") or "", x.get("id") or ""), reverse=True)

    prev_date, prev_data = load_previous_snapshot(snapshot_dir, today_str)
    comparison = build_comparison(all_items, prev_date, prev_data)

    existing_dates = set(list_snapshot_dates(snapshot_dir))
    existing_dates.add(today_str)
    available_snapshots = sorted(existing_dates, reverse=True)

    return {
        "metadata": {
            "project": "MSI Company Analysis Agent",
            "section": "Daily Company News",
            "target_company": "MSI / 微星科技 (2377)",
            "competitors": ["GIGABYTE / 技嘉科技 (2376)", "ASUS / 華碩電腦 (2357)"],
            "last_checked": now_iso,
            "snapshot_date": today_str,
            "retention_days": 30,
            "available_snapshots": available_snapshots,
            "languages": ["en", "zh-TW"],
            "compliance_note_en": "Only headlines, dates, brief summaries, and source links from public feeds are stored; full copyrighted articles are never republished.",
            "compliance_note_zh": "僅保存公開來源之新聞標題、日期、簡要摘要與來源連結，不轉載完整受著作權保護之文章全文。",
        },
        "comparison_with_previous": comparison,
        "feed_statuses": feed_statuses,
        "items": all_items,
    }


def main():
    now_dt = datetime.now(timezone.utc)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    prune_old_snapshots(SNAPSHOT_DIR, keep_days=30, reference_dt=now_dt)

    payload = build_payload(now_dt, SNAPSHOT_DIR)

    PROCESSED_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PROCESSED_OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved company news to {PROCESSED_OUTPUT}")

    if FRONTEND_OUTPUT.parent.exists():
        FRONTEND_OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Synced company news to {FRONTEND_OUTPUT}")

    snapshot_path = SNAPSHOT_DIR / f"company_news_{now_dt.strftime('%Y-%m-%d')}.json"
    snapshot_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved daily news snapshot to {snapshot_path}")


if __name__ == "__main__":
    main()