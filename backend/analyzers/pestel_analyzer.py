"""
Company Analysis Agent - PESTEL Analyzer
Run from project root:
    python backend/analyzers/pestel_analyzer.py

Inputs:
    data/processed/pestel_evidence_seed.json
    data/processed/cbc_usd_twd_annual_summary.json (optional but expected)

Output:
    data/processed/pestel_analysis.json

Uses Groq API (GROQ_API_KEY in project-root .env).
The model may interpret evidence, but must not invent facts or sources.
"""

import json
import os
import re
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
EVIDENCE_FILE = ROOT / "data" / "processed" / "pestel_evidence_seed.json"
FX_FILE = ROOT / "data" / "processed" / "cbc_usd_twd_annual_summary.json"
OUTPUT_FILE = ROOT / "data" / "processed" / "pestel_analysis.json"

MODEL = os.getenv("GROQ_MODEL", "openai/gpt-oss-120b")
FACTORS = [
    ("Political", "政治"),
    ("Economic", "經濟"),
    ("Social", "社會"),
    ("Technological", "科技"),
    ("Environmental", "環境"),
    ("Legal", "法律"),
]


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


def read_json(path, required=True):
    if not path.exists():
        if required:
            raise FileNotFoundError(f"找不到必要檔案：{path.relative_to(ROOT)}")
        return None
    return json.loads(path.read_text(encoding="utf-8"))


def extract_json(text):
    """Handle either pure JSON or a fenced JSON response."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned)
    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start < 0 or end <= start:
        raise ValueError("AI 回應中找不到有效 JSON 物件")
    return json.loads(cleaned[start:end + 1])


def build_economic_evidence(fx_payload):
    if not fx_payload:
        return {
            "factor": "Economic",
            "topic": "經濟資料尚未載入",
            "fact": "目前未找到中央銀行 2021–2025 年度匯率摘要檔。",
            "source_name": "Unavailable",
            "source_url": "",
            "published_or_updated": "",
            "relevance_to_msi": "匯率可能影響出口收入換算、進口零組件成本及毛利，但目前沒有可供分析的本專案匯率數據。",
            "limitations": "不可推測匯率趨勢；需先完成中央銀行月平均匯率資料處理。",
            "quality": "Unavailable",
            "interpretation_type": "Economic exposure"
        }

    meta = fx_payload.get("metadata", {})
    records = fx_payload.get("records", [])
    annual_lines = []
    for row in records:
        annual_lines.append({
            "year": row.get("year"),
            "annual_mean_of_monthly_averages": row.get("annual_mean_of_monthly_averages"),
            "yoy_change_percent": row.get("yoy_change_percent"),
            "unit": row.get("unit"),
            "status": row.get("status"),
            "calculation": row.get("calculation"),
        })
    return {
        "factor": "Economic",
        "topic": "新臺幣兌美元匯率（2021–2025）",
        "fact": "中央銀行公布的月平均匯率，經本專案將每年12個月平均值作算術平均，得到年度摘要。",
        "annual_data": annual_lines,
        "source_name": meta.get("source", "中央銀行"),
        "source_url": "https://cpx.cbc.gov.tw/Data/ExportToEnAPIInfo",
        "published_or_updated": meta.get("period", "2021–2025"),
        "relevance_to_msi": "微星有海外銷售及跨國供應鏈，美元匯率變動可能影響外幣收入換算、零組件採購成本及毛利；實際影響需搭配公司外幣曝險、避險與採購結構判斷。",
        "limitations": meta.get("method_note", "年度值為計算值，不是央行官方年度平均匯率；匯率變化不等於微星實際匯兌損益。"),
        "quality": "Calculated from CBC monthly published observations",
        "interpretation_type": "Currency and cost exposure"
    }


def make_prompt(factor_en, factor_zh, evidence):
    return f"""
你是企業策略與產業分析師。請針對台灣上市公司「微星科技 MSI（2377）」撰寫 PESTEL 的「{factor_en}（{factor_zh}）」分析。

分析期間以 2021–2025 為主；法規、政策可使用資料中明示的公告或生效日期。
只能根據提供的證據分析。不可自行新增統計數字、公司事實、法規要求、來源或網址。
請嚴格區分「來源事實」與「分析推論」。若證據不足，明確標示 Unclear 或 Unavailable，不要硬湊機會或威脅。
不可把產業數據寫成 MSI 公司數據；不可把產品發表寫成營收、市占率或訂單證明；不可暗示 MSI 違法。
每個分析項目都要指出 evidence_topics，對應下方 evidence 的 topic。

請只回傳合法 JSON，格式如下：
{{
  "factor": "{factor_en}",
  "factor_zh": "{factor_zh}",
  "executive_summary": "80至150字繁體中文摘要",
  "items": [
    {{
      "title": "分析項目標題",
      "impact": "Opportunity 或 Threat 或 Neutral 或 Unclear",
      "impact_level": "High 或 Medium 或 Low 或 Unclear",
      "likelihood": "High 或 Medium 或 Low 或 Unclear",
      "time_horizon": "Short-term 或 Medium-term 或 Long-term 或 Ongoing 或 Unclear",
      "evidence_topics": ["必須是輸入資料中的 topic"],
      "source_facts": ["只陳述來源明確支持的事實"],
      "msi_implication": "說明對 MSI 的具體可能影響",
      "strategic_response": "可執行的企業因應方向；若證據不足請寫需補充驗證",
      "uncertainty": "資料限制、適用條件或推論不確定性",
      "evidence_strength": "Strong 或 Moderate 或 Weak",
      "confidence": 0.0
    }}
  ],
  "overall_assessment": {{
    "opportunities": ["摘要"],
    "threats": ["摘要"],
    "neutral_or_unclear": ["摘要"],
    "key_monitoring_indicators": ["未來值得追蹤的指標"]
  }},
  "data_gaps": ["目前證據不足的部分"]
}}

要求：
- 每個 factor 產出 2 至 4 個 items；若資料不足，可少於 2 個並說明原因。
- confidence 是 0 到 1 的數字，代表分析信心，不是統計機率。
- impact_level 與 likelihood 必須保守，不可因為影響聽起來重要就填 High。
- strategic_response 不可假裝 MSI 已採取該行動。
- 全文使用繁體中文，欄位枚舉值照格式保留英文。
- 不要輸出 Markdown code fence。

證據資料：
{json.dumps(evidence, ensure_ascii=False, indent=2)}
"""


def call_groq(client, prompt, factor_en):
    last_error = None
    for attempt in range(3):
        try:
            response = client.chat.completions.create(
                model=MODEL,
                messages=[
                    {
                        "role": "system",
                        "content": "你是嚴謹的企業分析師，只能依據輸入證據推論，必須輸出符合指定 schema 的 JSON。"
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.2,
                response_format={"type": "json_object"},
            )
            return extract_json(response.choices[0].message.content)
        except Exception as exc:
            last_error = exc
            message = str(exc).lower()
            # A short pause can help with transient rate limits; don't loop endlessly.
            if attempt < 2 and any(term in message for term in ["rate", "429", "timeout", "503", "temporarily"]):
                wait_seconds = 8 * (attempt + 1)
                print(f"  {factor_en} 暫時失敗，{wait_seconds} 秒後重試：{exc}")
                time.sleep(wait_seconds)
            else:
                break
    raise RuntimeError(f"{factor_en} 分析失敗：{last_error}")


def validate_factor_result(result, factor_en, valid_topics):
    if result.get("factor") != factor_en:
        raise ValueError(f"AI 回傳 factor 不符：預期 {factor_en}，收到 {result.get('factor')}")
    if not isinstance(result.get("items"), list):
        raise ValueError(f"{factor_en} 的 items 不是陣列")
    for item in result["items"]:
        topics = item.get("evidence_topics", [])
        if not isinstance(topics, list):
            raise ValueError(f"{factor_en} 的 evidence_topics 格式錯誤")
        unknown = [topic for topic in topics if topic not in valid_topics]
        if unknown:
            raise ValueError(f"{factor_en} 使用了不存在的證據 topic：{unknown}")
        confidence = item.get("confidence")
        if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
            raise ValueError(f"{factor_en} 有 confidence 不在 0–1 範圍")
    return result


def main():
    load_env()
    api_key = os.getenv("GROQ_API_KEY")
    if not api_key:
        print("錯誤：找不到 GROQ_API_KEY。請確認專案根目錄 .env 有設定。")
        raise SystemExit(1)

    try:
        from groq import Groq
    except ImportError:
        print("錯誤：尚未安裝 groq。請在專案虛擬環境執行：python -m pip install groq")
        raise SystemExit(1)

    payload = read_json(EVIDENCE_FILE)
    evidence_rows = payload.get("evidence", [])
    if not evidence_rows:
        print("錯誤：pestel_evidence_seed.json 沒有 evidence 資料。")
        raise SystemExit(1)

    fx_payload = read_json(FX_FILE, required=False)
    economic_evidence = build_economic_evidence(fx_payload)

    grouped = {name: [] for name, _ in FACTORS}
    for row in evidence_rows:
        factor = row.get("factor")
        if factor in grouped:
            grouped[factor].append(row)
    grouped["Economic"].append(economic_evidence)

    client = Groq(api_key=api_key)
    results = []
    failures = []

    print("=" * 68)
    print("MSI PESTEL 分析器")
    print("=" * 68)
    print(f"證據資料：{len(evidence_rows)} 筆")
    print(f"經濟資料：{'已載入' if fx_payload else '未找到年度匯率摘要'}")
    print(f"使用模型：{MODEL}")
    print("將逐一分析六個面向，避免單次請求過大。")

    for index, (factor_en, factor_zh) in enumerate(FACTORS, start=1):
        factor_evidence = grouped[factor_en]
        topics = {row.get("topic") for row in factor_evidence if row.get("topic")}
        print(f"\n[{index}/6] {factor_en}（{factor_zh}）：{len(factor_evidence)} 組資料")
        try:
            prompt = make_prompt(factor_en, factor_zh, factor_evidence)
            result = call_groq(client, prompt, factor_en)
            result = validate_factor_result(result, factor_en, topics)
            result["evidence_count"] = len(factor_evidence)
            results.append(result)
            print(f"  完成：{len(result.get('items', []))} 項分析")
        except Exception as exc:
            failures.append({"factor": factor_en, "error": str(exc)})
            print(f"  失敗：{exc}")
        if index < len(FACTORS):
            time.sleep(2)

    output = {
        "metadata": {
            "project": "MSI Company Analysis Agent",
            "target_company": "微星科技（2377）",
            "period": "2021–2025；法規與政策依各筆證據日期",
            "generated_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "model": MODEL,
            "input_evidence_count": len(evidence_rows),
            "economic_fx_data_loaded": bool(fx_payload),
            "methodology": [
                "AI 僅依據輸入證據進行解釋，不自行補造事實或來源。",
                "impact_level、likelihood 與 confidence 是分析判斷，不是統計預測。",
                "產業資料不得視為 MSI 公司數據。",
                "法律與政策的實際適用性須依產品、地區、交易及法定門檻確認。",
                "分析結果需由使用者或研究者檢視，不構成法律或投資意見。"
            ],
            "completed_factors": [item["factor"] for item in results],
            "failed_factors": failures,
            "completion_status": "complete" if len(results) == 6 else "partial"
        },
        "factors": results
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)
    OUTPUT_FILE.write_text(json.dumps(output, ensure_ascii=False, indent=2), encoding="utf-8")

    print("\n" + "=" * 68)
    print(f"已輸出：{OUTPUT_FILE.relative_to(ROOT)}")
    print(f"完成面向：{len(results)}/6")
    if failures:
        print("失敗面向：")
        for failure in failures:
            print(f" - {failure['factor']}: {failure['error']}")
        print("可重新執行本程式；已成功的結果會在下一次重新產生。")
    else:
        print("六個面向皆已完成初版分析。")
    print("提醒：AI 分析仍需人工檢查來源對應、影響程度及推論合理性。")


if __name__ == "__main__":
    main()
