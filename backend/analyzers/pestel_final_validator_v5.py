"""
PESTEL Final Validator V5
Deterministic quality checks for the MSI PESTEL output.
Run from project root:
    python backend/analyzers/pestel_final_validator_v4.py

Checks:
- all 6 PESTEL factors and expected structure
- provenance IDs / URLs / source factor consistency
- topic-to-evidence consistency (including CBC FX evidence)
- source_facts vs original evidence (heuristic, not semantic fact-checking)
- unsupported numeric/date tokens in source_facts and summaries
- possible mixing of source facts and analytical inference
- missing limitations / confidence / impact metadata

The script does not call an LLM or modify pestel_analysis.json.
It writes data/processed/pestel_final_validation_report_v5.json.
"""
from __future__ import annotations

import json
import re
from collections import Counter
from datetime import datetime, timezone
from decimal import Decimal, InvalidOperation
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data" / "processed"
SEED_PATH = DATA / "pestel_evidence_seed.json"
ANALYSIS_PATH = DATA / "pestel_analysis.json"
CBC_PATH = DATA / "cbc_usd_twd_annual_summary.json"
REPORT_PATH = DATA / "pestel_final_validation_report_v5.json"

EXPECTED_FACTORS = {"Political", "Economic", "Social", "Technological", "Environmental", "Legal"}
VALID_IMPACTS = {"Opportunity", "Threat", "Neutral", "Mixed", "Unclear"}
VALID_LEVELS = {"Low", "Medium", "High"}
# 只檢查較明確的推論語句；「可能」與「顯示」容易誤傷條件式法規及「顯示卡」等名詞。
INFERENCE_MARKERS = (
    "有助於", "有機會", "意味著", "因此可推論", "推測", "預期將",
    "將使公司", "可能導致公司", "值得關注的是", "可望提升"
)
# 避免把 31.1916 的尾數 1916 誤認成年份；數字本身不強制帶單位。
NUMBER_RE = re.compile(r"(?<![\d.])(?:\d{1,3}(?:,\d{3})+|\d+(?:\.\d+)?)(?:%|％|倍|億元|萬元|元|兆元|MWh|tCO2e|公噸|小時|年|月|日)?(?![\d.])")
DATE_RE = re.compile(r"(?<![\d.])(?:19|20)\d{2}(?:[-/年.]\d{1,2}(?:[-/月.]\d{1,2}日?)?)?(?![\d.])")

def read_json(path: Path) -> Any:
    if not path.exists():
        raise FileNotFoundError(f"缺少必要檔案：{path}")
    with path.open("r", encoding="utf-8-sig") as f:
        return json.load(f)

def norm(s: Any) -> str:
    return re.sub(r"\s+", "", str(s or "")).replace("（", "(").replace("）", ")").casefold()

def get_seed_records(seed: Any) -> list[dict]:
    rows = seed.get("evidence", []) if isinstance(seed, dict) else seed
    if not isinstance(rows, list):
        raise ValueError("證據檔缺少 evidence 陣列")
    return [r for r in rows if isinstance(r, dict)]

def collect_text(value: Any) -> str:
    # CBC JSON 的年度匯率是數值型態（float），必須轉成文字納入比對。
    if isinstance(value, (str, int, float)) and not isinstance(value, bool):
        return str(value)
    if isinstance(value, list):
        return " ".join(collect_text(x) for x in value)
    if isinstance(value, dict):
        return " ".join(collect_text(v) for v in value.values())
    return ""

def add_issue(issues: list, severity: str, code: str, factor: str, title: str, detail: str):
    issues.append({
        "severity": severity,
        "code": code,
        "factor": factor,
        "item": title,
        "detail": detail
    })

def numeric_values(text: str) -> list[tuple[Decimal, bool, str]]:
    """擷取完整數值；回傳 (數值, 是否百分比, 原始 token)。"""
    values = []
    pattern = re.compile(r"(?<![\d.])\d+(?:\.\d+)?\s*[%％]?(?![\d.])")
    for match in pattern.finditer(text or ""):
        token = match.group(0).strip()
        is_percent = token.endswith(("%", "％"))
        raw = token.rstrip("%％").strip()
        try:
            values.append((Decimal(raw), is_percent, token))
        except InvalidOperation:
            continue
    return values


def unsupported_numeric_tokens(text: str, evidence_text: str) -> list[str]:
    """允許來源數值經合理四捨五入呈現，例如 6.36% 對應 6.3619%。"""
    evidence_values = numeric_values(evidence_text)
    unsupported = []
    seen = set()
    for value, is_percent, token in numeric_values(text):
        matched = False
        for evidence_value, evidence_is_percent, _ in evidence_values:
            if is_percent != evidence_is_percent:
                continue
            # 百分比允許 0.005 個百分點的四捨五入差異；
            # 一般小數使用更嚴格的 0.00005 容差。
            tolerance = Decimal("0.005") if is_percent else Decimal("0.00005")
            if abs(value - evidence_value) <= tolerance:
                matched = True
                break
        if not matched and token not in seen:
            unsupported.append(token)
            seen.add(token)
    return unsupported

def main() -> None:
    seed = read_json(SEED_PATH)
    analysis = read_json(ANALYSIS_PATH)
    seed_rows = get_seed_records(seed)
    cbc = read_json(CBC_PATH) if CBC_PATH.exists() else None

    # V2 provenance IDs are seed-001... based on source order.
    id_to_seed = {
        f"seed-{i:03d}": row for i, row in enumerate(seed_rows, start=1)
    }
    seed_url_to_row = {
        str(row.get("source_url", "")).strip(): row
        for row in seed_rows if row.get("source_url")
    }
    all_seed_text = " ".join(
        collect_text({k: v for k, v in row.items() if k not in {"source_url", "additional_sources"}})
        for row in seed_rows
    )
    cbc_text = collect_text(cbc) if cbc is not None else ""

    # CBC 的 yoy_change_percent 欄位本身代表百分比，但 JSON 數值不含 % 符號。
    # 將其明確轉成百分比文字供比對；對負值同時加入絕對值，
    # 以支援報告用「升值／貶值幅度 2.86%」描述變動幅度的寫法。
    if isinstance(cbc, dict):
        cbc_records = cbc.get("records", [])
        if isinstance(cbc_records, list):
            cbc_percent_tokens = []
            for record in cbc_records:
                if not isinstance(record, dict):
                    continue
                change = record.get("yoy_change_percent")
                if isinstance(change, (int, float)) and not isinstance(change, bool):
                    cbc_percent_tokens.append(f"{change}%")
                    cbc_percent_tokens.append(f"{abs(change)}%")
            cbc_text += " " + " ".join(cbc_percent_tokens)

    issues: list[dict] = []
    factors = analysis.get("factors", []) if isinstance(analysis, dict) else []
    factor_names = [str(f.get("factor", "")) for f in factors if isinstance(f, dict)]
    missing_factors = EXPECTED_FACTORS - set(factor_names)
    extra_factors = set(factor_names) - EXPECTED_FACTORS

    for factor in sorted(missing_factors):
        add_issue(issues, "ERROR", "MISSING_FACTOR", factor, "", "缺少必要的 PESTEL 面向。")
    for factor in sorted(extra_factors):
        add_issue(issues, "WARNING", "UNKNOWN_FACTOR", factor, "", "出現非預期的 PESTEL 面向。")
    if len(factor_names) != len(set(factor_names)):
        add_issue(issues, "ERROR", "DUPLICATE_FACTOR", "", "", "PESTEL 面向有重複。")

    total_items = linked_items = checked_refs = 0
    for factor_obj in factors:
        factor = str(factor_obj.get("factor", ""))
        summary = str(factor_obj.get("executive_summary", ""))
        items = factor_obj.get("items", [])
        if not isinstance(items, list):
            add_issue(issues, "ERROR", "INVALID_ITEMS", factor, "", "items 必須是陣列。")
            continue

        # Check summary numeric/date claims against available evidence corpus.
        for token in unsupported_numeric_tokens(summary, all_seed_text + " " + cbc_text):
            add_issue(issues, "WARNING", "SUMMARY_NUMBER_NOT_IN_EVIDENCE", factor, "Executive summary", f"摘要出現未在目前證據文字中找到的數字／日期：{token}。請人工確認是否有其他資料來源。")

        for item in items:
            total_items += 1
            title = str(item.get("title", ""))
            refs = item.get("evidence_refs", [])
            if not isinstance(refs, list) or not refs:
                add_issue(issues, "ERROR", "NO_EVIDENCE_REF", factor, title, "分析項目沒有 evidence_refs。")
                refs = []
            else:
                linked_items += 1

            item_seed_rows = []
            for ref in refs:
                checked_refs += 1
                rid = str(ref.get("evidence_id", ""))
                if rid == "cbc-usd-twd-annual-summary":
                    if factor != "Economic":
                        add_issue(issues, "ERROR", "CBC_WRONG_FACTOR", factor, title, "CBC 匯率資料被引用在非 Economic 面向。")
                    if cbc is None:
                        add_issue(issues, "ERROR", "CBC_FILE_MISSING", factor, title, "分析引用 CBC，但找不到 CBC 摘要檔。")
                    continue
                source_row = id_to_seed.get(rid)
                if source_row is None:
                    add_issue(issues, "ERROR", "UNKNOWN_EVIDENCE_ID", factor, title, f"證據 ID {rid!r} 不存在於目前 seed 的順序 ID 對照表。")
                    continue
                item_seed_rows.append(source_row)
                if source_row.get("factor") != factor:
                    add_issue(issues, "ERROR", "FACTOR_MISMATCH", factor, title, f"引用的 {rid} 屬於 {source_row.get('factor')}，與分析面向不一致。")
                expected_url = str(source_row.get("source_url", "")).strip()
                ref_url = str(ref.get("source_url", "")).strip()
                if expected_url and ref_url != expected_url:
                    add_issue(issues, "ERROR", "SOURCE_URL_MISMATCH", factor, title, f"{rid} 的 URL 與原始 seed 不一致。")
                if expected_url and expected_url not in item.get("source_urls", []):
                    add_issue(issues, "WARNING", "URL_LIST_MISSING", factor, title, f"source_urls 未列出 {rid} 的原始 URL。")

            # Check evidence_topics against cited source topics.
            cited_topics = {norm(r.get("topic")) for r in item_seed_rows if r.get("topic")}
            requested_topics = {norm(t) for t in item.get("evidence_topics", [])}
            if item_seed_rows and requested_topics and not any(
                a == b or a in b or b in a or ("reach" in a and "reach" in b)
                for a in requested_topics for b in cited_topics
            ) and factor != "Economic":
                add_issue(issues, "WARNING", "TOPIC_REF_MISMATCH", factor, title, "evidence_topics 與所引用 seed 的 topic 不相符，請確認是否錯配來源。")

            source_facts = item.get("source_facts", [])
            if not isinstance(source_facts, list) or not source_facts:
                add_issue(issues, "WARNING", "MISSING_SOURCE_FACTS", factor, title, "缺少 source_facts，無法清楚區分來源事實與分析。")
                source_facts = []
            source_corpus = " ".join(
                collect_text(r) for r in item_seed_rows
            ) + " " + cbc_text
            for fact in source_facts:
                fact_text = str(fact)
                if any(marker in fact_text for marker in INFERENCE_MARKERS):
                    add_issue(issues, "WARNING", "INFERENCE_IN_SOURCE_FACTS", factor, title, f"source_facts 可能混入推論語句：{fact_text[:110]}")
                # Numeric/date checks are heuristic; compare against the complete seed + CBC corpus.
                unsupported = unsupported_numeric_tokens(fact_text, all_seed_text + " " + cbc_text)
                for token in unsupported:
                    add_issue(issues, "WARNING", "FACT_NUMBER_NOT_IN_EVIDENCE", factor, title, f"source_facts 出現未在目前證據文字中找到的數字／日期：{token}。")

            # Check analytical metadata and caveats.
            if item.get("impact") not in VALID_IMPACTS:
                add_issue(issues, "WARNING", "INVALID_IMPACT", factor, title, f"impact 值不在預期集合：{item.get('impact')!r}。")
            if item.get("impact_level") not in VALID_LEVELS:
                add_issue(issues, "WARNING", "INVALID_IMPACT_LEVEL", factor, title, "impact_level 缺漏或格式不正確。")
            if item.get("likelihood") not in VALID_LEVELS:
                add_issue(issues, "WARNING", "INVALID_LIKELIHOOD", factor, title, "likelihood 缺漏或格式不正確。")
            confidence = item.get("confidence")
            if not isinstance(confidence, (int, float)) or not 0 <= confidence <= 1:
                add_issue(issues, "WARNING", "INVALID_CONFIDENCE", factor, title, "confidence 必須是 0 到 1 之間的數值。")
            if not item.get("uncertainty"):
                add_issue(issues, "WARNING", "MISSING_UNCERTAINTY", factor, title, "缺少 uncertainty，應說明資料限制或判斷不確定性。")
            if not item.get("msi_implication"):
                add_issue(issues, "WARNING", "MISSING_MSI_IMPLICATION", factor, title, "缺少對微星的影響說明。")
            if not item.get("strategic_response"):
                add_issue(issues, "WARNING", "MISSING_STRATEGIC_RESPONSE", factor, title, "缺少策略回應建議。")

    severity_counts = Counter(i["severity"] for i in issues)
    status = "PASS_WITH_WARNINGS" if severity_counts["ERROR"] == 0 and issues else (
        "PASS" if not issues else "FAIL"
    )
    report = {
        "validator": "PESTEL Final Validator V5",
        "validated_at": datetime.now(timezone.utc).isoformat(),
        "project": analysis.get("metadata", {}).get("project", "MSI Company Analysis Agent"),
        "input_evidence_count": len(seed_rows),
        "cbc_summary_loaded": cbc is not None,
        "factor_count": len(factor_names),
        "item_count": total_items,
        "items_with_provenance": linked_items,
        "provenance_coverage": round(linked_items / total_items, 4) if total_items else 0,
        "checked_references": checked_refs,
        "status": status,
        "issue_counts": dict(severity_counts),
        "issues": issues,
        "limitations": [
            "此工具是規則式驗證，不是完整語意查核；數字比對採證據全文 token 集合，仍可能有誤報或漏報。",
            "source_facts 的文字是否忠實轉述原始來源，仍需人工閱讀來源頁面確認；推論詞彙掃描只作提示，不代表違規或錯誤。",
            "CBC 匯率資料若未保留原始中央銀行 URL、擷取日期及計算方法，仍需補齊來源中繼資料。",
            "impact、likelihood、confidence 與策略回應屬分析判斷，不是來源直接證明的客觀事實。"
        ],
        "recommendation": "先處理所有 ERROR，再人工檢視 WARNING；不要因 PASS 就宣稱所有分析結論已獲官方來源證實。"
    }
    REPORT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with REPORT_PATH.open("w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)

    print("PESTEL Final Validator V5 完成")
    print(f"分析項目：{total_items}")
    print(f"具來源追溯：{linked_items} ({report['provenance_coverage']:.0%})")
    print(f"檢查來源參照：{checked_refs}")
    print(f"狀態：{status}")
    print(f"錯誤：{severity_counts['ERROR']} | 警告：{severity_counts['WARNING']}")
    if issues:
        print("\n問題摘要：")
        for issue in issues[:30]:
            print(f"[{issue['severity']}] {issue['code']} | {issue['factor']} | {issue['item']} | {issue['detail']}")
        if len(issues) > 30:
            print(f"...另有 {len(issues)-30} 筆，請查看完整報告。")
    print(f"\n報告輸出：{REPORT_PATH.relative_to(ROOT)}")

if __name__ == "__main__":
    main()
