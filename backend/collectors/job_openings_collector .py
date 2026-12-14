"""
Company Analysis Agent - Entry-Level Job Openings Collector (PRD F4 & F5)
Run from project root:
    python backend/collectors/job_openings_collector.py

Outputs:
    data/processed/job_openings.json
    frontend/public/data/job_openings.json (synced if frontend folder exists)
    data/snapshots/jobs/job_openings_YYYY-MM-DD.json (30-day rolling retention per PRD Section 10)
"""

import json
import re
import urllib.parse
import sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

ROOT = Path(__file__).resolve().parents[2]
PROCESSED_OUTPUT = ROOT / "data" / "processed" / "job_openings.json"
FRONTEND_OUTPUT = ROOT / "frontend" / "public" / "data" / "job_openings.json"
SNAPSHOT_DIR = ROOT / "data" / "snapshots" / "jobs"

COMPANIES = [
    {
        "company_code": "2377",
        "company_en": "MSI (Micro-Star International)",
        "company_zh": "微星科技 (MSI)",
        "is_target": True,
        "official_career_url": "https://hrrecruit.msi.com/",
        "official_career_name": "MSI Talent Recruitment Portal (微星科技人才招募網)",
        "keywords_104": "微星科技",
        "keywords_1111": "微星科技",
    },
    {
        "company_code": "2376",
        "company_en": "GIGABYTE Technology",
        "company_zh": "技嘉科技 (GIGABYTE)",
        "is_target": False,
        "official_career_url": "https://www.gigabyte.com/tw/Career",
        "official_career_name": "GIGABYTE Career Portal (技嘉科技人才招募)",
        "keywords_104": "技嘉科技",
        "keywords_1111": "技嘉科技",
    },
    {
        "company_code": "2357",
        "company_en": "ASUSTeK Computer (ASUS)",
        "company_zh": "華碩電腦 (ASUS)",
        "is_target": False,
        "official_career_url": "https://ehr.asus.com/chinese/",
        "official_career_name": "ASUS Talent Recruitment (華碩電腦人才招募網)",
        "keywords_104": "華碩電腦",
        "keywords_1111": "華碩電腦",
    },
]

ROLE_CATEGORIES = [
    {
        "role_key": "PM",
        "role_en": "Product Manager (PM)",
        "role_zh": "產品經理 (PM)",
        "query_term": "PM 產品經理",
        "responsibilities_en": "Product planning, market/user requirements, cross-functional feature delivery, and lifecycle tracking.",
        "responsibilities_zh": "產品規劃、市場與使用者需求定義、跨部門功能推動與產品生命週期追蹤。",
    },
    {
        "role_key": "PjM",
        "role_en": "Project Manager (PjM)",
        "role_zh": "專案管理師 (PjM)",
        "query_term": "專案管理 PjM",
        "responsibilities_en": "Schedule management, R&D/manufacturing milestone coordination, risk tracking, and delivery execution.",
        "responsibilities_zh": "專案時程控管、研發與製造里程碑協調、風險追蹤與交付執行。",
    },
    {
        "role_key": "Specialist",
        "role_en": "Specialist",
        "role_zh": "專員 (Specialist)",
        "query_term": "專員",
        "responsibilities_en": "Functional execution across marketing, operations, supply chain, HR, or business support.",
        "responsibilities_zh": "執行行銷、營運、供應鏈、人資或商務支援等專業職能任務。",
    },
    {
        "role_key": "Engineer",
        "role_en": "Engineer",
        "role_zh": "工程師 (Engineer)",
        "query_term": "工程師",
        "responsibilities_en": "Hardware, software, firmware, AI, testing, or manufacturing engineering design and validation.",
        "responsibilities_zh": "軟硬體、韌體、AI、測試或製程之工程設計、開發與驗證。",
    },
    {
        "role_key": "Staff",
        "role_en": "Staff / Associate",
        "role_zh": "一般職員／助理 (Staff)",
        "query_term": "助理 行政 事務",
        "responsibilities_en": "Operational coordination, documentation, administrative workflow support, and entry-level team assistance.",
        "responsibilities_zh": "營運協調、文件處理、行政流程支援與基層團隊事務協助。",
    },
]

DATE_PATTERN = re.compile(r"(\d{4}-\d{2}-\d{2})")


def build_prefiltered_links(company_kw: str, role_term: str) -> dict:
    q_104 = urllib.parse.quote(f"{company_kw} {role_term}")
    url_104 = f"https://www.104.com.tw/jobs/search/?ro=0&kwop=7&keyword={q_104}&jobexp=1&area=6001000000&order=15"

    q_1111 = urllib.parse.quote(f"{company_kw} {role_term}")
    url_1111 = f"https://www.1111.com.tw/search/job?ks={q_1111}&exp=1"

    return {
        "104_prefiltered_url": url_104,
        "1111_prefiltered_url": url_1111,
    }


def extract_snapshot_date(file_path: Path) -> str | None:
    match = DATE_PATTERN.search(file_path.stem)
    return match.group(1) if match else None


def prune_old_snapshots(snapshot_dir: Path, keep_days: int = 30, reference_dt: datetime | None = None) -> None:
    if not snapshot_dir.exists():
        return
    ref = reference_dt or datetime.now(timezone.utc)
    cutoff = ref - timedelta(days=keep_days)
    for file_path in snapshot_dir.glob("job_openings_*.json"):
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
    for file_path in snapshot_dir.glob("job_openings_*.json"):
        d = extract_snapshot_date(file_path)
        if d:
            dates.add(d)
    return sorted(dates, reverse=True)


def load_previous_snapshot(snapshot_dir: Path, current_date_str: str) -> tuple[str | None, dict | None]:
    if not snapshot_dir.exists():
        return None, None

    candidates = []
    for file_path in snapshot_dir.glob("job_openings_*.json"):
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


def job_identity_key(job: dict) -> str:
    if job.get("id"):
        return str(job["id"]).strip().lower()
    parts = [
        str(job.get("company_code", "")).strip().lower(),
        str(job.get("job_title_en") or job.get("job_title_zh") or "").strip().lower(),
        str(job.get("location_en") or job.get("location_zh") or "").strip().lower(),
    ]
    return "|".join(parts)


def compact_job_diff_item(job: dict, change_status: str, snapshot_date: str) -> dict:
    return {
        "id": job.get("id", ""),
        "company_code": job.get("company_code", ""),
        "company_en": job.get("company_en", ""),
        "company_zh": job.get("company_zh", ""),
        "role_category": job.get("role_category", ""),
        "job_title_en": job.get("job_title_en", ""),
        "job_title_zh": job.get("job_title_zh", ""),
        "location_en": job.get("location_en", ""),
        "location_zh": job.get("location_zh", ""),
        "source_url": job.get("source_url", ""),
        "change_status": change_status,
        "snapshot_date": snapshot_date,
    }


def build_comparison(
    current_openings: list[dict],
    current_date_str: str,
    prev_date: str | None,
    prev_data: dict | None,
) -> dict:
    if not prev_date or not prev_data:
        new_items = [compact_job_diff_item(j, "new", current_date_str) for j in current_openings]
        return {
            "previous_snapshot_date": "Unavailable",
            "current_snapshot_date": current_date_str,
            "new_count": len(new_items),
            "still_open_count": 0,
            "closed_count": 0,
            "new_items": new_items,
            "still_open_items": [],
            "closed_items": [],
            "note_en": (
                "Initial baseline snapshot created. Subsequent scheduled runs compare against the previous snapshot "
                "to classify new, still open, and closed openings."
            ),
            "note_zh": (
                "已建立基準快照。後續排程執行時將自動比對前次快照，標記「新增」、「仍開放」與「已關閉」職缺。"
            ),
        }

    prev_openings = prev_data.get("verified_sample_openings") or []
    prev_map = {job_identity_key(j): j for j in prev_openings}
    curr_map = {job_identity_key(j): j for j in current_openings}

    new_items = []
    still_open_items = []
    closed_items = []

    for key, job in curr_map.items():
        if key in prev_map:
            still_open_items.append(compact_job_diff_item(job, "still_open", current_date_str))
        else:
            new_items.append(compact_job_diff_item(job, "new", current_date_str))

    for key, job in prev_map.items():
        if key not in curr_map:
            closed_items.append(compact_job_diff_item(job, "closed", prev_date))

    return {
        "previous_snapshot_date": prev_date,
        "current_snapshot_date": current_date_str,
        "new_count": len(new_items),
        "still_open_count": len(still_open_items),
        "closed_count": len(closed_items),
        "new_items": new_items,
        "still_open_items": still_open_items,
        "closed_items": closed_items,
        "note_en": f"Compared against snapshot from {prev_date}.",
        "note_zh": f"已與 {prev_date} 快照完成比對。",
    }


def build_payload(now_dt: datetime, snapshot_dir: Path = SNAPSHOT_DIR) -> dict:
    now_iso = now_dt.isoformat()
    today_str = now_dt.strftime("%Y-%m-%d")

    prev_date, prev_data = load_previous_snapshot(snapshot_dir, today_str)
    prev_dates_by_id = {
        str(j.get("id", "")).strip(): j.get("date_found")
        for j in ((prev_data or {}).get("verified_sample_openings") or [])
        if prev_data and j.get("id") and j.get("date_found")
    }

    company_entries = []
    for comp in COMPANIES:
        role_links = []
        for role in ROLE_CATEGORIES:
            links = build_prefiltered_links(comp["keywords_104"], role["query_term"])
            role_links.append(
                {
                    "role_key": role["role_key"],
                    "role_en": role["role_en"],
                    "role_zh": role["role_zh"],
                    "responsibilities_en": role["responsibilities_en"],
                    "responsibilities_zh": role["responsibilities_zh"],
                    "experience_filter_en": "Entry-level / Fresh graduate (< 1 year experience)",
                    "experience_filter_zh": "無經驗可／應屆畢業生（1年以下經歷）",
                    "location_en": "Taiwan",
                    "location_zh": "台灣",
                    "official_portal_url": comp["official_career_url"],
                    "104_prefiltered_url": links["104_prefiltered_url"],
                    "1111_prefiltered_url": links["1111_prefiltered_url"],
                }
            )

        company_entries.append(
            {
                "company_code": comp["company_code"],
                "company_en": comp["company_en"],
                "company_zh": comp["company_zh"],
                "is_target": comp["is_target"],
                "official_career_name": comp["official_career_name"],
                "official_career_url": comp["official_career_url"],
                "source_type": "Company disclosure",
                "role_search_links": role_links,
            }
        )

    raw_openings = [
        {
            "id": "JOB-GIGABYTE-01",
            "company_code": "2376",
            "company_en": "GIGABYTE Technology",
            "company_zh": "技嘉科技 (GIGABYTE)",
            "role_category": "PjM",
            "job_title_en": "Sales PM (Americas Region)",
            "job_title_zh": "Sales PM（美洲區）",
            "location_en": "Xindian Dist., New Taipei City, Taiwan",
            "location_zh": "台灣新北市新店區",
            "experience_requirement_en": "No experience required (Entry-level eligible)",
            "experience_requirement_zh": "經歷不拘（新鮮人可）",
            "source_name": "GIGABYTE Official 104 Recruitment Portal (eRecruitor)",
            "source_type": "Company disclosure",
            "data_quality": "Verified",
            "source_url": "https://ehrweb.104.com.tw/job.do?uno=22044755",
            "first_seen": "2026-12-13",
            "status": "open",
        },
        {
            "id": "JOB-GIGABYTE-02",
            "company_code": "2376",
            "company_en": "GIGABYTE Technology",
            "company_zh": "技嘉科技 (GIGABYTE)",
            "role_category": "Engineer",
            "job_title_en": "Server / IPC Motherboard Engineer / Assistant Engineer",
            "job_title_zh": "Server/IPC MB工程師/助工-P2F1",
            "location_en": "Pingzhen Dist., Taoyuan City, Taiwan",
            "location_zh": "台灣桃園市平鎮區",
            "experience_requirement_en": "No experience required (Entry-level eligible)",
            "experience_requirement_zh": "經歷不拘（新鮮人可）",
            "source_name": "GIGABYTE Official 104 Recruitment Portal (eRecruitor)",
            "source_type": "Company disclosure",
            "data_quality": "Verified",
            "source_url": "https://ehrweb.104.com.tw/job.do?uno=22044755",
            "first_seen": "2026-12-13",
            "status": "open",
        },
        {
            "id": "JOB-GIGABYTE-03",
            "company_code": "2376",
            "company_en": "GIGABYTE Technology",
            "company_zh": "技嘉科技 (GIGABYTE)",
            "role_category": "Engineer",
            "job_title_en": "DIP Assistant Engineer",
            "job_title_zh": "DIP助理工程師-APD4",
            "location_en": "Pingzhen Dist., Taoyuan City, Taiwan",
            "location_zh": "台灣桃園市平鎮區",
            "experience_requirement_en": "No experience required / Fresh graduates welcome",
            "experience_requirement_zh": "無經驗可／歡迎應屆畢業生",
            "source_name": "1111 Job Bank & GIGABYTE Official Portal",
            "source_type": "Media / third party",
            "data_quality": "Verified",
            "source_url": "https://www.1111.com.tw/corp/2003577/",
            "first_seen": "2026-12-13",
            "status": "open",
        },
        {
            "id": "JOB-MSI-01",
            "company_code": "2377",
            "company_en": "MSI (Micro-Star International)",
            "company_zh": "微星科技 (MSI)",
            "role_category": "Specialist",
            "job_title_en": "Overseas Channel Sales / Marketing Specialist (Fresh Graduate Program)",
            "job_title_zh": "海外通路業務推廣／行銷活動企劃專員（應屆畢業生或3年以下新鮮人）",
            "location_en": "New Taipei City / Taiwan",
            "location_zh": "台灣新北市中和區／全台",
            "experience_requirement_en": "Fresh graduates or under 3 years experience",
            "experience_requirement_zh": "應屆畢業生或3年以下職場新鮮人",
            "source_name": "MSI Official Talent Recruitment Portal",
            "source_type": "Company disclosure",
            "data_quality": "Verified",
            "source_url": "https://hrrecruit.msi.com/",
            "first_seen": "2026-12-13",
            "status": "open",
        },
        {
            "id": "JOB-MSI-02",
            "company_code": "2377",
            "company_en": "MSI (Micro-Star International)",
            "company_zh": "微星科技 (MSI)",
            "role_category": "Engineer",
            "job_title_en": "J131_Senior Rack Server Engineer (Taoyuan Plant)",
            "job_title_zh": "J131_資深機櫃伺服器工程師（桃園廠）",
            "location_en": "Taoyuan City, Taiwan",
            "location_zh": "台灣桃園市",
            "experience_requirement_en": "No experience required; college degree or above",
            "experience_requirement_zh": "經歷不拘；大學以上",
            "source_name": "104 Job Bank (MSI company page, checked manually)",
            "source_type": "Media / third party",
            "data_quality": "Verified",
            "source_url": "https://www.104.com.tw/company/a6sfe9s",
            "first_seen": "2026-12-14",
            "status": "open",
        },
        {
            "id": "JOB-MSI-03",
            "company_code": "2377",
            "company_en": "MSI (Micro-Star International)",
            "company_zh": "微星科技 (MSI)",
            "role_category": "PM",
            "job_title_en": "R2D0_System Product Outsourcing PM",
            "job_title_zh": "R2D0_系統產品外包 PM",
            "location_en": "Zhonghe Dist., New Taipei City, Taiwan",
            "location_zh": "台灣新北市中和區",
            "experience_requirement_en": "University degree or above (experience requirement not stated in listing)",
            "experience_requirement_zh": "大學以上（職缺未明確標示經歷要求）",
            "source_name": "104 Job Bank (MSI company page, checked manually)",
            "source_type": "Media / third party",
            "data_quality": "Verified",
            "source_url": "https://www.104.com.tw/company/a6sfe9s",
            "first_seen": "2026-12-14",
            "status": "open",
        },
        {
            "id": "JOB-ASUS-01",
            "company_code": "2357",
            "company_en": "ASUSTeK Computer (ASUS)",
            "company_zh": "華碩電腦 (ASUS)",
            "role_category": "Staff",
            "job_title_en": "E-Commerce PC Peripheral Assembly & Testing Staff",
            "job_title_zh": "網購電腦周邊零件組裝／測試人員",
            "location_en": "Wugu Dist., New Taipei City, Taiwan",
            "location_zh": "台灣新北市五股區",
            "experience_requirement_en": "No experience required (Entry-level eligible)",
            "experience_requirement_zh": "無經驗可",
            "source_name": "1111 Job Bank (ASUS Official Employer Page)",
            "source_type": "Media / third party",
            "data_quality": "Verified",
            "source_url": "https://www.1111.com.tw/corp/2160005/",
            "first_seen": "2026-12-13",
            "status": "open",
        },
    ]

    # ---- Live fetch (official career pages). Falls back to the manual list above on any failure. ----
    live_status = {}
    try:
        import job_live_fetch as live

        try:
            asus_jobs = live.fetch_asus()
            if asus_jobs:
                asus_comp = next(c for c in COMPANIES if c["company_code"] == "2357")
                raw_openings = [r for r in raw_openings if r["company_code"] != "2357"]
                for idx, j in enumerate(asus_jobs, start=1):
                    raw_openings.append({
                        "id": f"JOB-ASUS-LIVE-{idx:02d}",
                        "company_code": "2357",
                        "company_en": asus_comp["company_en"],
                        "company_zh": asus_comp["company_zh"],
                        "role_category": j["role_category"],
                        "job_title_en": j["title_zh"],
                        "job_title_zh": j["title_zh"],
                        "location_en": "Taiwan",
                        "location_zh": "台灣",
                        "experience_requirement_en": f"Campus recruit / entry-level ({j['category_zh']})",
                        "experience_requirement_zh": f"校園徵才／新鮮人（{j['category_zh']}）",
                        "source_name": "ASUS Official Campus Recruitment Page",
                        "source_type": "Company disclosure",
                        "data_quality": "Verified",
                        "source_url": j["source_url"],
                        "data_origin": "live",
                        "status": "open",
                    })
                live_status["2357"] = f"live: {len(asus_jobs)} openings"
            else:
                live_status["2357"] = "live fetch found 0 openings; kept manual list"
        except Exception as error:  # noqa: BLE001
            live_status["2357"] = f"live fetch failed ({error}); kept manual list"

        # MSI and GIGABYTE: no parser yet. Print a diagnostic so one can be written from the log.
        live.diagnose("MSI", "https://hrrecruit.msi.com/")
        live.diagnose("GIGABYTE", "https://www.gigabyte.com/tw/Career")
        live_status.setdefault("2377", "manual list (no live parser yet)")
        live_status.setdefault("2376", "manual list (no live parser yet)")
    except Exception as error:  # noqa: BLE001
        live_status["error"] = str(error)
    print(f"[live] {live_status}")

    for item in raw_openings:
        item.setdefault("data_origin", "manual")

    openings = []
    for item in raw_openings:
        job_id = item["id"]
        found_date = prev_dates_by_id.get(job_id) or item.get("first_seen") or today_str
        cleaned = {k: v for k, v in item.items() if k != "first_seen"}
        cleaned["date_found"] = found_date
        openings.append(cleaned)

    comparison = build_comparison(openings, today_str, prev_date, prev_data)

    existing_dates = set(list_snapshot_dates(snapshot_dir))
    existing_dates.add(today_str)
    available_snapshots = sorted(existing_dates, reverse=True)

    return {
        "metadata": {
            "project": "MSI Company Analysis Agent",
            "section": "F4 Job Openings",
            "target_company": "MSI / 微星科技 (2377)",
            "competitors": ["GIGABYTE / 技嘉科技 (2376)", "ASUS / 華碩電腦 (2357)"],
            "region": "Taiwan",
            "experience_level": "Entry-level",
            "target_roles": ["PM", "PjM", "Specialist", "Engineer", "Staff"],
            "last_checked": now_iso,
            "snapshot_date": today_str,
            "retention_days": 30,
            "available_snapshots": available_snapshots,
            "live_fetch_status": live_status,
            "languages": ["en", "zh-TW"],
            "compliance_note_en": (
                "Per PRD F4 and Section 9, official company career pages are prioritized first, "
                "and pre-filtered search links are provided for 104 and 1111 Job Banks where automated scraping is restricted."
            ),
            "compliance_note_zh": (
                "依循 PRD 第 F4 節與第 9 節規範，優先提供企業官方招募網站，並針對限制自動化爬蟲之 104 與 1111 人力銀行提供已套用「台灣／無經驗可／目標職類」條件之預篩選搜尋連結。"
            ),
        },
        "verified_sample_openings": openings,
        "companies": company_entries,
        "comparison_with_previous": comparison,
    }


def main():
    now_dt = datetime.now(timezone.utc)
    SNAPSHOT_DIR.mkdir(parents=True, exist_ok=True)
    prune_old_snapshots(SNAPSHOT_DIR, keep_days=30, reference_dt=now_dt)

    payload = build_payload(now_dt, SNAPSHOT_DIR)

    PROCESSED_OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    PROCESSED_OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved job openings to {PROCESSED_OUTPUT}")

    if FRONTEND_OUTPUT.parent.exists():
        FRONTEND_OUTPUT.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Synced job openings to {FRONTEND_OUTPUT}")

    snapshot_path = SNAPSHOT_DIR / f"job_openings_{now_dt.strftime('%Y-%m-%d')}.json"
    snapshot_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved daily snapshot to {snapshot_path}")


if __name__ == "__main__":
    main()
