import os
import json
import re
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


NAMES = {"2377": ("微星", "MSI"), "2357": ("華碩", "ASUS"), "2376": ("技嘉", "GIGABYTE")}


def yi(v):
    """NT$ thousands -> 億元."""
    return f"{v / 100000:,.1f}億元"


def bn(v):
    """NT$ thousands -> NT$ billion."""
    return f"NT${v / 1000000:,.1f} billion"


def load_annual() -> dict:
    records = load_json_safe(DATA_DIR / "annual_financial_data.json", {}).get("records") or []
    out = {}
    for r in records:
        values = {k: v.get("value") for part in ("performance", "ratios") for k, v in r.get(part, {}).items()}
        out[str(r["company_code"]), int(r["year"])] = values
    if not out:
        raise FileNotFoundError("annual_financial_data.json has no records.")
    return out


def annual_context(annual: dict) -> list:
    """Figures with their units already attached, so the model never converts units."""
    rows = []
    for (code, year), v in sorted(annual.items()):
        row = {"company": NAMES[code][1], "year": year}
        for key in ("revenue", "operating_income", "net_income"):
            row[key] = {"zh": yi(v[key]), "en": bn(v[key])}
        for key in ("gross_margin_percent", "operating_margin_percent", "net_margin_percent",
                    "roa_percent", "roe_percent", "inventory_turnover",
                    "receivables_turnover", "total_asset_turnover"):
            row[key] = round(v[key], 2)
        rows.append(row)
    return rows


def peer_comparison(annual: dict) -> dict:
    """Written by code, not by the AI (PRD section 11: numbers come from code)."""
    year = max(y for _, y in annual)
    m, a, g = (annual[c, year] for c in ("2377", "2357", "2376"))
    zh, en = [], []

    def line(key, label_zh, label_en, unit_zh="%", unit_en="%"):
        zh.append(f"{year}年{label_zh}：微星 {m[key]:.2f}{unit_zh}、華碩 {a[key]:.2f}{unit_zh}、技嘉 {g[key]:.2f}{unit_zh}。")
        en.append(f"{label_en} in {year}: MSI {m[key]:.2f}{unit_en}, ASUS {a[key]:.2f}{unit_en}, GIGABYTE {g[key]:.2f}{unit_en}.")

    zh.append(f"{year}年營收：微星 {yi(m['revenue'])}、華碩 {yi(a['revenue'])}、技嘉 {yi(g['revenue'])}；"
              f"華碩約為微星的 {a['revenue'] / m['revenue']:.1f} 倍，技嘉約為 {g['revenue'] / m['revenue']:.1f} 倍。")
    en.append(f"Revenue in {year}: MSI {bn(m['revenue'])}, ASUS {bn(a['revenue'])}, GIGABYTE {bn(g['revenue'])}. "
              f"ASUS is about {a['revenue'] / m['revenue']:.1f} times MSI's size and GIGABYTE about {g['revenue'] / m['revenue']:.1f} times.")
    line("gross_margin_percent", "毛利率", "Gross margin")
    line("operating_margin_percent", "營業利益率", "Operating margin")
    line("roe_percent", "ROE", "ROE")
    line("total_asset_turnover", "總資產週轉率", "Total asset turnover", "次", " times")
    return {"peer_comparison_zh": zh, "peer_comparison_en": en}


def wrong_amounts(synthesis: dict, annual: dict, revenue: list) -> list:
    """Return money amounts in the AI text that match no figure in the data (e.g. 10x unit slips)."""
    known = [v[k] for v in annual.values() for k in ("revenue", "operating_income", "net_income")]
    known += [r[k] for r in revenue for k in ("monthly_revenue", "previous_month_revenue",
              "same_month_last_year_revenue", "year_to_date_revenue", "last_year_year_to_date_revenue")]
    text = json.dumps(synthesis, ensure_ascii=False).replace("\u202f", " ")
    found = [(m.group(0), float(m.group(1).replace(",", "")) * 100000)
             for m in re.finditer(r"([\d,]+(?:\.\d+)?)\s*億", text)]
    found += [(m.group(0), float(m.group(1).replace(",", "")) * 1000000)
              for m in re.finditer(r"([\d,]+(?:\.\d+)?)[\s\u202f]*billion", text)]
    return [s for s, v in found if not any(abs(v - k) <= max(k * 0.005, 6000) for k in known)]


def build_prompt(annual: dict, live_ctx: dict) -> str:
    return f"""
You are updating the bilingual ('en' and 'zh-TW') synthesis for MSI (微星科技, TWSE: 2377) on the Insights tab.
Use ONLY the annual figures and live context below. Do NOT invent numbers, URLs, or facts.
Financial data is provided for all three companies: MSI, ASUS and GIGABYTE.
Copy money amounts exactly as written (億元 for Chinese, NT$ billion for English). Never convert units.
If a granular breakdown is missing, state that limitation clearly instead of guessing.

Return ONLY valid JSON matching this exact structure:
{{
  "executive_summary_zh": "...",
  "executive_summary_en": "...",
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

ANNUAL FIGURES (calculated by code):
{json.dumps(annual_context(annual), ensure_ascii=False)}

LIVE & CROSS-SECTION CONTEXT:
{json.dumps(live_ctx, ensure_ascii=False, indent=2)}
"""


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
        try:
            resp = Groq(api_key=GROQ_API_KEY).chat.completions.create(
                model=GROQ_MODEL,
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2,
                max_completion_tokens=8192,
            )
            content = resp.choices[0].message.content or ""
            return _extract_json_object(content), f"groq:{GROQ_MODEL}"
        except Exception as error:
            print(f"::warning::Groq failed, trying Gemini: {error}")

    if GEMINI_API_KEY and genai is not None:
        client = genai.Client(api_key=GEMINI_API_KEY)
        resp = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt,
            config={"response_mime_type": "application/json"},
        )
        return _extract_json_object(resp.text or ""), f"gemini:{GEMINI_MODEL}"

    raise RuntimeError("No AI service produced an answer.")


def main():
    existing = load_json_safe(OUTPUT_FRONTEND, None) or load_json_safe(OUTPUT_PRIMARY, {})
    if not existing:
        raise FileNotFoundError("financial_insights.json not found.")

    live_ctx = build_live_context()
    annual = load_annual()
    revenue = load_json_safe(DATA_DIR / "monthly_revenue.json", [])
    live_ctx["msi_recent_monthly_revenue"] = [
        {"period": r["period"], "zh": yi(r["monthly_revenue"]), "en": bn(r["monthly_revenue"]),
         "month_growth_percent": round(r["month_growth_percent"], 2),
         "year_growth_percent": round(r["year_growth_percent"], 2),
         "year_to_date_growth_percent": round(r["year_to_date_growth_percent"], 2)}
        for r in revenue if str(r.get("company_code")) == "2377"
    ]
    prompt = build_prompt(annual, live_ctx)
    for _ in range(2):
        bilingual_syn, used_model = call_llm(prompt)
        bad = wrong_amounts(bilingual_syn, annual, revenue)
        if not bad:
            break
        print(f"::warning::AI text has amounts that are not in the data: {bad}")
    else:
        print("::warning::Insights not updated; the previous text is kept.")
        return
    bilingual_syn.update(peer_comparison(annual))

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
