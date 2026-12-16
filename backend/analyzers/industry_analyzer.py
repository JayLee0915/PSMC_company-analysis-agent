"""
Company Analysis Agent - Industry Analyzer (PRD F2.2)
Run from project root:
    python backend/analyzers/industry_analyzer.py

Inputs:
    data/processed/industry_evidence_seed.json
    data/processed/cbc_usd_twd_annual_summary.json (optional macro FX context)
    data/processed/monthly_revenue.json (live TWSE monthly revenue)
    data/processed/company_news.json (live daily company news)

Output:
    data/processed/industry_analysis.json
    frontend/public/data/industry_analysis.json (synced for SPA if frontend folder exists)

Uses Groq API (GROQ_API_KEY in project-root .env) as primary AI service,
and Gemini API (GEMINI_API_KEY in project-root .env) as backup (PRD Section 11).
The model may interpret evidence, but must not invent facts, numbers, or sources.
"""

import json
import os
import sys
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_FILE = ROOT / "data" / "processed" / "industry_evidence_seed.json"
FX_FILE = ROOT / "data" / "processed" / "cbc_usd_twd_annual_summary.json"
REVENUE_FILE = ROOT / "data" / "processed" / "monthly_revenue.json"
NEWS_FILE = ROOT / "data" / "processed" / "company_news.json"
OUTPUT_FILE = ROOT / "data" / "processed" / "industry_analysis.json"
FRONTEND_OUTPUT_FILE = ROOT / "frontend" / "public" / "data" / "industry_analysis.json"

GROQ_MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
GEMINI_MODEL = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")


def load_env():
    """Load project-root .env without requiring python-dotenv."""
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


def load_live_industry_context() -> dict:
    """Load latest TWSE monthly revenue and recent company news for weekly live updates."""
    context = {}
    if REVENUE_FILE.exists():
        try:
            context["latest_monthly_revenue"] = json.loads(REVENUE_FILE.read_text(encoding="utf-8"))
        except Exception as e:
            print(f"[WARN] Could not read {REVENUE_FILE}: {e}", file=sys.stderr)

    if NEWS_FILE.exists():
        try:
            news_data = json.loads(NEWS_FILE.read_text(encoding="utf-8"))
            # company_news.json stores the headlines under "items" (not "articles").
            articles = news_data.get("items", []) if isinstance(news_data, dict) else news_data
            if isinstance(articles, list):
                context["recent_company_news"] = articles[:15]
        except Exception as e:
            print(f"[WARN] Could not read {NEWS_FILE}: {e}", file=sys.stderr)

    return context


def call_groq(prompt: str, api_key: str) -> str:
    """Primary AI service: Groq API (PRD Section 11)."""
    url = "https://api.groq.com/openai/v1/chat/completions"
    payload = {
        "model": GROQ_MODEL,
        "temperature": 0.2,
        "response_format": {"type": "json_object"},
        "messages": [
            {
                "role": "system",
                "content": (
                    "You are a strict financial and industry research analyst for Taiwan-listed companies. "
                    "Analyze ONLY the provided verified evidence and live weekly data. Never invent numbers, market sizes, or URLs. "
                    "If data is marked Unavailable, preserve 'Unavailable' explicitly. "
                    "Always separate facts from interpretations and return valid JSON in both English and Traditional Chinese."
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
    """Backup AI service: Gemini API free tier (PRD Section 11)."""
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
    """Try Groq first; fall back to Gemini if Groq fails or is unconfigured."""
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    gemini_key = os.getenv("GEMINI_API_KEY", "").strip()

    if groq_key:
        try:
            return call_groq(prompt, groq_key), f"groq:{GROQ_MODEL}"
        except Exception as e:
            print(f"[WARN] Groq API failed ({e}), attempting Gemini fallback...", file=sys.stderr)

    if gemini_key:
        try:
            return call_gemini(prompt, gemini_key), f"gemini:{GEMINI_MODEL}"
        except Exception as e:
            raise RuntimeError(f"Both Groq and Gemini API calls failed. Last error: {e}") from e

    raise RuntimeError("Missing GROQ_API_KEY (and GEMINI_API_KEY backup) in environment or .env")


def build_prompt(seed: dict, fx_summary: dict | None, live_context: dict) -> str:
    return f"""
You are generating the Industry Analysis section (PRD F2.2) for **MSI (微星科技, TWSE: 2377)**, whose fixed comparable peers are **ASUS (華碩, 2357)** and **GIGABYTE (技嘉, 2376)**.

STRICT RULES (PRD Section 8, 9, 11):
1. Use ONLY the facts and sources inside the INPUT EVIDENCE JSON and LIVE WEEKLY DATA below. Do NOT invent any numbers, percentages, or URLs.
2. Incorporate recent developments from LIVE WEEKLY DATA (latest TWSE monthly revenue and recent news for MSI, ASUS, and GIGABYTE) into the summary and trends where relevant.
3. Provide EVERY text field in BOTH English (`_en`) and Traditional Chinese (`_zh`) with identical numbers and consistent terminology (e.g., gross margin = 毛利率, motherboard = 主機板, graphics card = 顯示卡).
4. Clearly separate **fact** (directly from evidence/live data) and **interpretation** (analytical reasoning for MSI).
5. Keep every `source_type` ("Open data", "Company disclosure", "Media / third party") and `data_quality` ("Verified", "Estimated", "Unavailable") label intact.

INPUT EVIDENCE JSON:
{json.dumps(seed["evidence"], ensure_ascii=False, indent=2)}

LIVE WEEKLY DATA (TWSE Monthly Revenue & Recent News):
{json.dumps(live_context, ensure_ascii=False, indent=2)}

OPTIONAL FX MACRO CONTEXT:
{json.dumps(fx_summary, ensure_ascii=False) if fx_summary else "Not loaded"}

Return a single JSON object matching this exact schema:
{{
  "executive_summary_en": "Plain-language 3-4 sentence overview of MSI's industry environment, growth drivers, and competitive pressures.",
  "executive_summary_zh": "以淺顯易懂的繁體中文撰寫 3-4 句微星所處產業環境、成長動能與競爭壓力總覽。",
  "industry_definition": {{
    "sector_name_en": "Computer and Peripheral Equipment (Gaming PC, Motherboards, GPUs & AI Hardware)",
    "sector_name_zh": "電腦及週邊設備業（電競 PC、主機板、顯示卡與 AI 硬體）",
    "summary_en": "...",
    "summary_zh": "...",
    "core_segments_en": ["Motherboards", "Discrete Graphics Cards (GPUs)", "Gaming Laptops & Desktops", "Gaming Monitors & Peripherals", "AIoT & Enterprise Servers"],
    "core_segments_zh": ["主機板", "獨立顯示卡（GPU）", "電競筆電與桌機", "電競顯示器與周邊", "AIoT 與企業級伺服器"],
    "sources": [{{"evidence_id": "IND-01", "source_name": "...", "source_url": "...", "source_type": "...", "data_quality": "..."}}]
  }},
  "market_size_and_growth": {{
    "summary_en": "...",
    "summary_zh": "...",
    "metrics": [
      {{
        "metric_name_en": "...",
        "metric_name_zh": "...",
        "value_en": "...",
        "value_zh": "...",
        "period": "...",
        "statement_type": "fact",
        "data_quality": "Verified | Estimated | Unavailable",
        "source_type": "Open data | Media / third party",
        "source_name": "...",
        "source_url": "...",
        "note_en": "...",
        "note_zh": "..."
      }}
    ]
  }},
  "key_industry_trends": [
    {{
      "trend_title_en": "...",
      "trend_title_zh": "...",
      "fact_en": "...",
      "fact_zh": "...",
      "interpretation_for_msi_en": "...",
      "interpretation_for_msi_zh": "...",
      "impact_direction": "opportunity | threat | mixed",
      "data_quality": "Verified | Estimated",
      "source_type": "...",
      "source_name": "...",
      "source_url": "..."
    }}
  ],
  "porters_five_forces": {{
    "plain_language_summary_en": "...",
    "plain_language_summary_zh": "...",
    "forces": [
      {{
        "force_en": "Competitive Rivalry",
        "force_zh": "現有競爭者威脅",
        "intensity": "High | Moderate | Low",
        "intensity_zh": "高 | 中 | 低",
        "statement_type": "interpretation",
        "rationale_en": "...",
        "rationale_zh": "...",
        "evidence_ids": ["IND-01", "IND-06"]
      }},
      {{
        "force_en": "Bargaining Power of Suppliers",
        "force_zh": "供應商議價能力",
        "intensity": "High",
        "intensity_zh": "高",
        "statement_type": "interpretation",
        "rationale_en": "...",
        "rationale_zh": "...",
        "evidence_ids": ["IND-03", "IND-06"]
      }},
      {{
        "force_en": "Bargaining Power of Buyers",
        "force_zh": "購買者議價能力",
        "intensity": "Moderate to High",
        "intensity_zh": "中高",
        "statement_type": "interpretation",
        "rationale_en": "...",
        "rationale_zh": "...",
        "evidence_ids": ["IND-03", "IND-05"]
      }},
      {{
        "force_en": "Threat of Substitutes",
        "force_zh": "替代品威脅",
        "intensity": "Moderate",
        "intensity_zh": "中",
        "statement_type": "interpretation",
        "rationale_en": "...",
        "rationale_zh": "...",
        "evidence_ids": ["IND-05", "IND-06"]
      }},
      {{
        "force_en": "Threat of New Entrants",
        "force_zh": "潛在進入者威脅",
        "intensity": "Low to Moderate",
        "intensity_zh": "低至中",
        "statement_type": "interpretation",
        "rationale_en": "...",
        "rationale_zh": "...",
        "evidence_ids": ["IND-01", "IND-06"]
      }}
    ]
  }}
}}
"""


def main():
    load_env()
    if not EVIDENCE_FILE.exists():
        raise FileNotFoundError(f"Missing input evidence file: {EVIDENCE_FILE}")

    seed = json.loads(EVIDENCE_FILE.read_text(encoding="utf-8"))
    fx_summary = json.loads(FX_FILE.read_text(encoding="utf-8")) if FX_FILE.exists() else None
    live_context = load_live_industry_context()

    import analysis_guard

    current = analysis_guard.load_current(FRONTEND_OUTPUT_FILE, OUTPUT_FILE)
    prompt = build_prompt(seed, fx_summary, live_context) + analysis_guard.template_instructions(current)
    analysis_body, used_model = analysis_guard.generate_checked(prompt, generate_with_fallback, current)

    now_iso = datetime.now(timezone.utc).isoformat()
    final_output = {
        "metadata": {
            "project": "MSI Company Analysis Agent",
            "section": "F2.2 Industry Analysis",
            "target_company": "MSI / 微星科技 (2377)",
            "comparable_peers": ["ASUS / 華碩 (2357)", "GIGABYTE / 技嘉 (2376)"],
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
    print(f"[OK] Saved industry analysis to {OUTPUT_FILE}")

    if FRONTEND_OUTPUT_FILE.parent.exists():
        FRONTEND_OUTPUT_FILE.write_text(json.dumps(final_output, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"[OK] Synced industry analysis to {FRONTEND_OUTPUT_FILE}")


if __name__ == "__main__":
    main()
