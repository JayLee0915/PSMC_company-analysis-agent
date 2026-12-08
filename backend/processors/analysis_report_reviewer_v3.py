"""
Company Analysis Agent - Analysis Report Reviewer V3
Fixes the V2 false positive: explicit statements that turnover alone
cannot establish bad-debt risk are not treated as unsupported assertions.
"""

import json
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = ROOT / "backend" / "ai" / "analysis_results" / "stage_3_synthesis_v3.json"
DATA_PATH = ROOT / "frontend" / "public" / "data" / "annual_financial_data.json"
OUTPUT_PATH = ROOT / "data" / "reports" / "analysis_review_report_v4.json"

COMPANY_NAMES = {"2377": "MSI", "2357": "ASUS", "2376": "GIGABYTE"}


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def metric_series(records, company_code, metric_key, section):
    result = []
    for record in sorted(records, key=lambda x: x.get("year", 0)):
        if str(record.get("company_code")) != str(company_code):
            continue
        item = record.get(section, {}).get(metric_key)
        value = item.get("value") if isinstance(item, dict) else item
        if isinstance(value, (int, float)):
            result.append({"year": record.get("year"), "value": float(value)})
    return result


def add(findings, severity, code, title, detail, evidence=None):
    findings.append({
        "severity": severity,
        "code": code,
        "title": title,
        "detail": detail,
        "evidence": evidence or [],
    })


def check_completeness(records, findings):
    expected = {(code, year) for code in COMPANY_NAMES for year in range(2021, 2026)}
    actual = {(str(r.get("company_code")), r.get("year")) for r in records}
    missing = sorted(expected - actual)
    if missing:
        add(findings, "ERROR", "DATA_MISSING", "年度財務資料不完整",
            f"缺少 {len(missing)} 筆公司年度資料。",
            [f"{code} / {year}" for code, year in missing])
    else:
        add(findings, "PASS", "DATA_COMPLETE", "年度財務資料完整",
            "三家公司 2021–2025 年資料均存在。")


def check_limitations(analysis, findings):
    peer_comparison = analysis.get("peer_comparison", [])
    for text in analysis.get("limitations", []):
        text = str(text)
        says_no_peer_metrics = (
            any(word in text for word in ["未提供", "缺乏", "沒有"])
            and any(word in text for word in ["競爭對手", "同類指標", "同業"])
        )
        if says_no_peer_metrics and peer_comparison:
            add(findings, "ERROR", "LIMITATION_CONTRADICTION",
                "限制條件與報告內容矛盾",
                "報告宣稱缺少競爭對手同類指標，但 peer_comparison 已包含同業比較。",
                [text])


def is_explicitly_caveated_bad_debt_statement(text):
    """Return True when bad-debt wording is explicitly framed as unsupported."""
    caveats = [
        "不足以判定壞帳風險",
        "不能單獨證明壞帳風險",
        "無法單憑",
        "不能單憑",
        "不足以證明",
        "缺乏直接證據",
        "仍需搭配",
        "需搭配",
        "尚需",
    ]
    return any(phrase in text for phrase in caveats)


def check_turnover_and_bad_debt(analysis, records, findings):
    for risk in analysis.get("risks", []):
        finding = str(risk.get("finding", ""))
        evidence = str(risk.get("evidence", ""))
        combined = finding + " " + evidence
        company = str(risk.get("affected_company", "")).upper()

        mentions_bad_debt = any(word in combined for word in ["壞帳", "呆帳", "信用損失"])
        mentions_receivables = any(word in combined for word in ["應收帳款週轉率", "應收週轉率"])

        if mentions_bad_debt and mentions_receivables and not is_explicitly_caveated_bad_debt_statement(combined):
            add(findings, "WARNING", "BAD_DEBT_INFERENCE",
                "壞帳風險推論缺少直接證據",
                "應收帳款週轉率不能單獨證明壞帳風險增加；需要帳齡、逾期款項或備抵損失等資料。",
                [finding, evidence])

        if company == "GIGABYTE":
            for key, label in [
                ("inventory_turnover", "存貨週轉率"),
                ("receivables_turnover", "應收帳款週轉率"),
            ]:
                if label not in combined:
                    continue
                series = metric_series(records, "2376", key, "ratios")
                values = {p["year"]: p["value"] for p in series}
                if 2022 in values and 2025 in values and values[2025] > values[2022]:
                    recovery_words = ["回升", "恢復", "改善"]
                    if not any(word in combined for word in recovery_words):
                        add(findings, "WARNING", "RECOVERY_CONTEXT_MISSING",
                            f"技嘉{label}未交代後續恢復",
                            f"2022 年為 {values[2022]:.2f}，2025 年已回升至 {values[2025]:.2f}，但風險文字未明確交代恢復情況。",
                            [finding, evidence])


def check_trend_language(analysis, records, findings):
    metrics = {
        "毛利率": ("gross_margin_percent", "performance"),
        "營業利益率": ("operating_margin_percent", "performance"),
        "淨利率": ("net_margin_percent", "performance"),
        "ROA": ("roa_percent", "ratios"),
        "ROE": ("roe_percent", "ratios"),
    }
    strong_words = ["持續下降", "持續下滑", "逐年下降", "逐年下滑", "連年下滑"]

    def walk(value, output):
        if isinstance(value, dict):
            for child in value.values():
                walk(child, output)
        elif isinstance(value, list):
            for child in value:
                walk(child, output)
        elif isinstance(value, str):
            output.append(value)

    strings = []
    walk(analysis, strings)
    combined = "\n".join(strings)

    if not any(word in combined for word in strong_words):
        return

    for label, (key, section) in metrics.items():
        if label not in combined:
            continue
        series = metric_series(records, "2377", key, section)
        values = [p["value"] for p in series]
        if len(values) >= 3 and not all(values[i] <= values[i - 1] for i in range(1, len(values))):
            add(findings, "WARNING", "TREND_WORDING_TOO_STRONG",
                f"{label}趨勢措辭可能過強",
                "文字使用持續或逐年下降等措辭，但 MSI 該指標並非每年都下降；建議描述為整體較起點下降或交代年度波動。",
                [f"年度數值：{[round(v, 4) for v in values]}"])


def main():
    report = load_json(REPORT_PATH)
    financial = load_json(DATA_PATH)
    analysis = report.get("analysis", {})
    records = financial.get("records", [])

    findings = []
    check_completeness(records, findings)
    check_limitations(analysis, findings)
    check_turnover_and_bad_debt(analysis, records, findings)
    check_trend_language(analysis, records, findings)

    errors = sum(x["severity"] == "ERROR" for x in findings)
    warnings = sum(x["severity"] == "WARNING" for x in findings)
    passed = sum(x["severity"] == "PASS" for x in findings)
    status = "Needs Revision" if errors else ("Review Recommended" if warnings else "Passed")

    output = {
        "reviewer": "Analysis Report Reviewer",
        "version": "3.0",
        "reviewed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_report": str(REPORT_PATH.relative_to(ROOT)),
        "source_data": str(DATA_PATH.relative_to(ROOT)),
        "overall_status": status,
        "summary": {
            "total_findings": len(findings),
            "passed": passed,
            "warnings": warnings,
            "errors": errors,
        },
        "findings": findings,
        "disclaimer": "規則式初步審查無法完整理解所有語意、因果關係或產業背景。Passed 不代表整份報告已完成全面事實查核。",
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    print("=" * 58)
    print("Company Analysis Agent - Analysis Report Reviewer V3")
    print("=" * 58)
    print(f"審查報告：{REPORT_PATH}")
    print(f"總檢查項目：{len(findings)}")
    print(f"通過：{passed}")
    print(f"警告：{warnings}")
    print(f"錯誤：{errors}")
    print(f"整體狀態：{status}")
    print(f"輸出位置：{OUTPUT_PATH}")

    for item in findings:
        if item["severity"] in ("WARNING", "ERROR"):
            print(f"\n[{item['severity']}] {item['title']}")
            print(item["detail"])


if __name__ == "__main__":
    main()
