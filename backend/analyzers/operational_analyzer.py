"""
Company Analysis Agent - Operational Analyzer (PRD F2.3)
Run from project root:
    python backend/analyzers/operational_analyzer.py

Inputs:
    data/processed/operational_evidence_seed.json
    data/processed/job_openings.json (live hiring context)
    data/processed/company_news.json (live company news)
    data/processed/monthly_revenue.json (live TWSE monthly revenue)

Output:
    data/processed/company_operational.json
    frontend/public/data/company_operational.json (synced if frontend folder exists)
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_FILE = ROOT / "data" / "processed" / "operational_evidence_seed.json"
JOBS_FILE = ROOT / "data" / "processed" / "job_openings.json"
NEWS_FILE = ROOT / "data" / "processed" / "company_news.json"
REVENUE_FILE = ROOT / "data" / "processed" / "monthly_revenue.json"
OUTPUT_FILE = ROOT / "data" / "processed" / "company_operational.json"
FRONTEND_OUTPUT_FILE = ROOT / "frontend" / "public" / "data" / "company_operational.json"

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def load_env():
    env_file = ROOT / ".env"
    if not env_file.exists():
        return
    for line in env_file.read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, value = line.split("=", 1)
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        if key and key not in os.environ:
            os.environ[key] = value


def summarize_hiring(jobs_data: dict) -> dict:
    """Compact hiring context built from the real structure of job_openings.json."""
    meta = jobs_data.get("metadata") or {}
    openings = jobs_data.get("verified_sample_openings") or []
    names = {}
    by_company, by_role, by_origin = {}, {}, {}
    for job in openings:
        code = str(job.get("company_code"))
        names.setdefault(code, job.get("company_en") or code)
        by_company[code] = by_company.get(code, 0) + 1
        by_role.setdefault(code, {})
        role = job.get("role_category") or "Other"
        by_role[code][role] = by_role[code].get(role, 0) + 1
        origin = job.get("data_origin") or "manual"
        by_origin.setdefault(code, {})
        by_origin[code][origin] = by_origin[code].get(origin, 0) + 1
    change = jobs_data.get("comparison_with_previous") or {}
    return {
        "snapshot_date": meta.get("snapshot_date"),
        "experience_level": meta.get("experience_level"),
        "region": meta.get("region"),
        # Tells the model which companies' lists are live-scraped and which are curated by hand.
        "live_fetch_status": meta.get("live_fetch_status"),
        "entry_level_openings_by_company": {names[c]: n for c, n in by_company.items()},
        "role_mix_by_company": {names[c]: roles for c, roles in by_role.items()},
        "data_origin_by_company": {names[c]: o for c, o in by_origin.items()},
        "change_vs_previous_snapshot": {
            k: change.get(k)
            for k in ("previous_snapshot_date", "current_snapshot_date", "new_count", "still_open_count", "closed_count")
        },
    }


def load_live_operational_context() -> dict:
    """Load latest hiring trends, company news, and monthly revenue for MSI (2377)."""
    context = {}
    if REVENUE_FILE.exists():
        try:
            rev = json.loads(REVENUE_FILE.read_text(encoding="utf-8"))
            if isinstance(rev, list):
                context["msi_latest_revenue"] = [r for r in rev if r.get("company_code") == "2377"]
        except Exception as e:
            print(f"[WARN] Could not read {REVENUE_FILE}: {e}", file=sys.stderr)

    if JOBS_FILE.exists():
        try:
            jobs_data = json.loads(JOBS_FILE.read_text(encoding="utf-8"))
            if isinstance(jobs_data, dict):
                context["hiring_summary"] = summarize_hiring(jobs_data)
        except Exception as e:
            print(f"[WARN] Could not read {JOBS_FILE}: {e}", file=sys.stderr)

    if NEWS_FILE.exists():
        try:
            news_data = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
            # company_news.json stores the headlines under "items" (not "articles").
            articles = news_data.get("items", []) if isinstance(news_data, dict) else news_data
            if isinstance(articles, list):
                msi_news = [a for a in articles if a.get("company_code") == "2377" or "MSI" in str(a)]
                context["msi_recent_news"] = msi_news[:10]
        except Exception as e:
            print(f"[WARN] Could not read {NEWS_FILE}: {e}", file=sys.stderr)

    return context


def call_groq(prompt: str, api_key: str) -> str:
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": GROQ_MODEL,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict corporate and operational research analyst for MSI (TWSE: 2377). "
                    "Analyze ONLY the provided evidence and live weekly operational context. Never invent facts, numbers, or URLs. "
                    "Preserve 'Unavailable' when granular data is missing. "
                    "Separate facts from interpretations and return valid JSON in both English and Traditional Chinese."
                ),
            },
            {"role": "user", "content": prompt},
        ],
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
            "User-Agent": "MSI-Company-Analysis-Agent/1.0",
        },
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body["choices"][0]["message"]["content"]


def call_gemini(prompt: str, api_key: str) -> str:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={api_key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.2,
            "responseMimeType": "application/json",
        },
    }
    req = urllib.request.Request(
        url,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=240) as resp:
        body = json.loads(resp.read().decode("utf-8"))
        return body["candidates"][0]["content"]["parts"][0]["text"]


def generate_with_fallback(prompt: str) -> tuple[str, str]:
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

    if groq_key:
        try:
            return call_groq(prompt, groq_key), f"groq:{GROQ_MODEL}"
        except Exception as e:
            print(f"[WARN] Groq API failed ({e}), trying Gemini fallback...", file=sys.stderr)

    if gemini_key:
        try:
            return call_gemini(prompt, gemini_key), f"gemini:{GEMINI_MODEL}"
        except Exception as e:
            raise RuntimeError(f"Both Groq and Gemini API calls failed. Last error: {e}") from e

    raise RuntimeError("Missing GROQ_API_KEY (and GEMINI_API_KEY backup) in environment or .env")


def build_prompt(seed: dict, live_context: dict) -> str:
    return f"""
Generate the Company Analysis - Operational section (PRD F2.3) for MSI (微星科技, TWSE: 2377) in both English (_en) and Traditional Chinese (_zh).
Use ONLY the verified evidence and live weekly operational context below. Incorporate recent hiring trends, MSI news, and latest monthly revenue where relevant.
Do NOT invent numbers or URLs. Keep 'Unavailable' explicit where noted.

VERIFIED EVIDENCE:
{json.dumps(seed["evidence"], ensure_ascii=False, indent=2)}

LIVE WEEKLY OPERATIONAL CONTEXT (Hiring Trends, MSI News & Monthly Revenue):
{json.dumps(live_context, ensure_ascii=False, indent=2)}
"""


def main():
    load_env()
    if not EVIDENCE_FILE.exists():
        raise FileNotFoundError(f"Missing input evidence file: {EVIDENCE_FILE}")

    seed = json.loads(EVIDENCE_FILE.read_text(encoding="utf-8"))
    live_context = load_live_operational_context()
    import analysis_guard

    current = analysis_guard.load_current(FRONTEND_OUTPUT_FILE, OUTPUT_FILE)
    prompt = build_prompt(seed, live_context) + analysis_guard.template_instructions(current)
    analysis_body, used_model = analysis_guard.generate_checked(prompt, generate_with_fallback, current)

    now_iso = datetime.now(timezone.utc).isoformat()
    final_output = {
        "metadata": {
            "project": "MSI Company Analysis Agent",
            "section": "F2.3 Company Analysis — Operational",
            "target_company": "MSI / 微星科技 (2377)",
            "period": seed["scope"]["period"],
            "last_checked": now_iso,
            "last_rewritten": now_iso,
            "model": used_model,
            "input_evidence_count": len(seed["evidence"]),
            "languages": ["en", "zh-TW"],
            "methodology": seed["methodology"],
        },
        "evidence_sources": seed["evidence"],
        "analysis": analysis_body,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(final_output, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"[OK] Saved operational analysis to {OUTPUT_FILE}")

    if FRONTEND_OUTPUT_FILE.parent.exists():
        FRONTEND_OUTPUT_FILE.write_text(json.dumps(final_output, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Synced operational analysis to {FRONTEND_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
