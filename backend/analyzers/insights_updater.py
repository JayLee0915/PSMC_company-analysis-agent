import os
import json
from pathlib import Path
from datetime import datetime, timezone
from dotenv import load_dotenv

try:
    from groq import Groq
except ImportError:
    Groq = None

try:
    from google import genai
except ImportError:
    genai = None

ROOT = Path(__file__).resolve().parents[2]
load_dotenv(ROOT / ".env")

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-3.8-flash")

DATA_DIR = ROOT / "frontend" / "public" / "data"
OUTPUT_PRIMARY = ROOT / "data" / "processed" / "financial_insights.json"
OUTPUT_FRONTEND = DATA_DIR / "financial_insights.json"


def load_json_safe(path: Path, default):
    if not path.exists():
        return default
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except Exception:
        return default


def build_live_context() -> dict:
    news = load_json_safe(DATA_DIR / "company_news.json", {})
    revenue = load_json_safe(DATA_DIR / "monthly_revenue.json", [])
    jobs = load_json_safe(DATA_DIR / "job_openings.json", {})
    operational = load_json_safe(DATA_DIR / "company_operational.json", {})
    pestel = load_json_safe(DATA_DIR / "pestel_analysis.json", {})

    msi_news = [
        {
            "title": it.get("title_en") or it.get("title_zh") or it.get("title"),
            "published_date": it.get("published_date") or it.get("date_found"),
            "source_name": it.get("source_name"),
            "summary": it.get("summary_en") or it.get("summary_zh") or it.get("summary"),
        }
        for it in (news.get("items") or [])
        if str(it.get("company_code")) == "2377"
    ][:6]

    msi_rev = [
        r for r in (revenue if isinstance(revenue, list) else [])
        if str(r.get("company_code")) == "2377"
    ][-3:]

    msi_jobs = [
        {
            "job_title": j.get("job_title_en") or j.get("job_title_zh") or j.get("job_title"),
            "role_category": j.get("role_category"),
            "location": j.get("location_en") or j.get("location_zh") or j.get("location"),
        }
        for j in (jobs.get("verified_sample_openings") or [])
        if str(j.get("company_code")) == "2377"
    ][:8]

    op_analysis = operational.get("analysis") or {}
    pestel_factors = [
        {
            "factor": f.get("factor_en") or f.get("factor"),
            "summary": f.get("executive_summary_en") or f.get("executive_summary"),
        }
        for f in (pestel.get("factors") or [])
    ]

    return {
        "news_snapshot_date": (news.get("metadata") or {}).get("snapshot_date"),
        "msi_recent_news": msi_news,
        "msi_recent_monthly_revenue": msi_rev,
        "msi_sample_job_openings": msi_jobs,
        "operational_executive_summary_en": op_analysis.get("executive_summary_en"),
        "operational_executive_summary_zh": op_analysis.get("executive_summary_zh"),
        "pestel_highlights": pestel_factors,
    }


def build_prompt(existing_data: dict, live_ctx: dict) -> str:
    current_syn = ((existing_data.get("analysis") or {}).get("synthesis") or {})
    return f"""
You are updating the bilingual ('en' and 'zh-TW') synthesis for MSI (微星科技, TWSE: 2377) on the Insights tab.
Use ONLY the provided existing financial synthesis and live context below. Do NOT invent numbers, URLs, or facts.
If peer data (like GIGABYTE) or granular breakdown is missing in the context, state that limitation clearly instead of guessing.

Return ONLY valid JSON matching this exact structure:
{{
  "executive_summary_zh": "...",
  "executive_summary_en": "...",
  "peer_comparison_zh": ["..."],
  "peer_comparison_en": ["..."],
  "msi_strengths_zh": ["..."],
  "msi_strengths_en": ["..."],
  "msi_weaknesses_zh": ["..."],
  "msi_weaknesses_en": ["..."],
  "risks_zh": ["..."],
  "risks_en": ["..."],
  "watchlist_zh": ["..."],
  "watchlist_en": ["..."],
  "limitations_zh": ["..."],
  "limitations_en": ["..."]
}}

EXISTING FINANCIAL SYNTHESIS:
{json.dumps(current_syn, ensure_ascii=False, indent=2)}

LIVE & CROSS-SECTION CONTEXT:
{json.dumps(live_ctx, ensure_ascii=False, indent=2)}
"""


import re


def _extract_json_object(text: str) -> dict:
    raw = (text or "").strip()
    if not raw:
        raise ValueError("Empty response from LLM.")
    try:
        return json.loads(raw)
    except json.JSONDecodeError:
        fenced = re.search(r"```(?:json)?\s*(\{.*?\})\s*```", raw, flags=re.DOTALL)
        if fenced:
            return json.loads(fenced.group(1))
        start = raw.find("{")
        end = raw.rfind("}")
        if start != -1 and end != -1 and end > start:
            return json.loads(raw[start : end + 1])
        raise


def call_llm(prompt: str) -> tuple[dict, str]:
    if GROQ_API_KEY and Groq is not None:
        client = Groq(api_key=GROQ_API_KEY)
        try:
            resp = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_completion_tokens=8192,
                response_format={"type": "json_object"},
            )
            content = resp.choices[0].message.content or ""
            return _extract_json_object(content), f"groq:{GROQ_MODEL}"
        except Exception:
            resp = client.chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_completion_tokens=8192,
            )
            content = resp.choices[0].message.content or ""
            return _extract_json_object(content), f"groq:{GROQ_MODEL}"

    if GEMINI_API_KEY and genai is not None:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        return _extract_json_object(resp.text or ""), f"gemini:{GEMINI_MODEL}"

    raise RuntimeError("Missing GROQ_API_KEY or GEMINI_API_KEY in environment.")

    raise RuntimeError("Missing GROQ_API_KEY or GEMINI_API_KEY in environment.")


def main():
    existing = load_json_safe(OUTPUT_FRONTEND, None) or load_json_safe(OUTPUT_PRIMARY, {})
    if not existing:
        raise FileNotFoundError("financial_insights.json not found.")

    live_ctx = build_live_context()
    prompt = build_prompt(existing, live_ctx)
    bilingual_syn, used_model = call_llm(prompt)

    now_iso = datetime.now(timezone.utc).isoformat()
    existing.setdefault("analysis", {})
    syn = existing["analysis"].setdefault("synthesis", {})

    for key, val in bilingual_syn.items():
        syn[key] = val

    if bilingual_syn.get("executive_summary_zh"):
        syn["executive_summary"] = bilingual_syn["executive_summary_zh"]
    if bilingual_syn.get("peer_comparison_zh"):
        syn["peer_comparison"] = bilingual_syn["peer_comparison_zh"]
    if bilingual_syn.get("msi_strengths_zh"):
        syn["msi_strengths"] = bilingual_syn["msi_strengths_zh"]
    if bilingual_syn.get("msi_weaknesses_zh"):
        syn["msi_weaknesses"] = bilingual_syn["msi_weaknesses_zh"]
    if bilingual_syn.get("risks_zh"):
        syn["risks"] = bilingual_syn["risks_zh"]
    if bilingual_syn.get("watchlist_zh"):
        syn["watchlist"] = bilingual_syn["watchlist_zh"]
    if bilingual_syn.get("limitations_zh"):
        syn["limitations"] = bilingual_syn["limitations_zh"]

    existing["generated_at"] = now_iso
    existing["live_synced_at"] = now_iso
    existing["model"] = used_model

    for out_path in (OUTPUT_PRIMARY, OUTPUT_FRONTEND):
        out_path.parent.mkdir(parents=True, exist_ok=True)
        out_path.write_text(json.dumps(existing, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Updated {out_path}")


if __name__ == "__main__":
    main()
