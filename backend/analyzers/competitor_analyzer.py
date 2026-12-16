"""Weekly AI rewrite of the competitor text (reason, limit, comparison).

Numbers are NOT written by the AI: the page shows them from annual_financial_data.json.
If anything goes wrong, the previous file (or the built-in team text) stays on the page.
"""
import json
import re
from datetime import datetime, timezone

import insights_updater as base

OUTPUTS = (base.ROOT / "data" / "processed" / "competitor_analysis.json",
           base.DATA_DIR / "competitor_analysis.json")
CODES = ("2357", "2376")
FIELDS = ("why", "limit", "comparison")

# Product overlap as recorded by the team in PRD section 14.
TEAM_EVIDENCE = {
    "2357": "Major rival in motherboards, graphics cards and gaming laptops. Larger and more diversified, so relevant segments are compared rather than the whole company.",
    "2376": "Closest match in motherboards, graphics cards and gaming laptops. Larger server business, so relevant segments are compared.",
}


def build_prompt() -> str:
    annual = base.load_annual()
    news = base.load_json_safe(base.DATA_DIR / "company_news.json", {}).get("items") or []
    context = {
        "team_evidence": TEAM_EVIDENCE,
        "annual_figures": base.annual_context(annual),
        "recent_headlines": [
            {"company_code": n.get("company_code"), "date": n.get("published_date"), "title": n.get("title_zh")}
            for n in news
        ],
    }
    shape = {code: {f"{f}_{lang}": "..." for f in FIELDS for lang in ("zh", "en")} for code in CODES}
    return f"""Describe two competitors of MSI (2377): ASUS (2357) and GIGABYTE (2376).
For each write, in Traditional Chinese (zh) and plain English (en):
- why: why it is a comparable competitor (1-2 sentences)
- limit: the limits of comparing it with MSI (1-2 sentences)
- comparison: how its position differs from MSI, in words (2-3 sentences)
Use ONLY the context. Do not invent products, events or facts.
Do NOT write any money amount, percentage or ratio value. The page shows the numbers itself.
Return ONLY JSON with exactly this structure:
{json.dumps(shape, ensure_ascii=False)}

CONTEXT:
{json.dumps(context, ensure_ascii=False)}
"""


def problems(result: dict) -> list:
    out = []
    for code in CODES:
        for f in FIELDS:
            for lang in ("zh", "en"):
                text = (result.get(code) or {}).get(f"{f}_{lang}")
                if not isinstance(text, str) or not text.strip():
                    out.append(f"{code}.{f}_{lang} is empty")
                elif re.search(r"\d\s*(%|％|億|倍|billion|million|times)|NT\$", text):
                    out.append(f"{code}.{f}_{lang} contains a figure")
    return out


def main():
    try:
        prompt = build_prompt()
        for _ in range(2):
            result, model = base.call_llm(prompt)
            bad = problems(result)
            if not bad:
                break
            print(f"::warning::Competitor text rejected: {bad[:5]}")
        else:
            print("::warning::Competitor text not updated; the previous text is kept.")
            return
    except Exception as error:
        print(f"::warning::Competitor text not updated: {error}")
        return
    payload = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "model": model,
        "competitors": {code: {f"{f}_{lang}": result[code][f"{f}_{lang}"]
                               for f in FIELDS for lang in ("zh", "en")} for code in CODES},
    }
    for path in OUTPUTS:
        path.write_text(json.dumps(payload, ensure_ascii=False, indent=2), encoding="utf-8")
        print(f"[OK] Updated {path}")


if __name__ == "__main__":
    main()
