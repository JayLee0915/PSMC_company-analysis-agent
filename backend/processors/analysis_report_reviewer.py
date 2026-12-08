"""
Company Analysis Agent - Analysis Report Reviewer
Stage 5: Deterministic review of AI-generated financial analysis.

This reviewer does NOT call an AI API. It compares the Stage 3 report with
annual_financial_data.json and flags claims that need human review.
"""

import json
import re
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
REPORT_PATH = ROOT / "backend" / "ai" / "analysis_results" / "stage_3_synthesis_v2.json"
DATA_PATH = ROOT / "frontend" / "public" / "data" / "annual_financial_data.json"
OUTPUT_PATH = ROOT / "data" / "reports" / "analysis_review_report.json"

COMPANY_NAMES = {
    "2377": "MSI",
    "2357": "ASUS",
    "2376": "GIGABYTE",
}


def load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_value(container, key):
    item = container.get(key)
    if isinstance(item, dict):
        return item.get("value")
    return item


def metric_series(records, company_code, metric_key, section):
    values = []
    company_records = [
        item for item in records
        if str(item.get("company_code")) == str(company_code)
    ]
    for record in sorted(company_records, key=lambda item: item.get("year", 0)):
        source = record.get(section, {})
        value = get_value(source, metric_key)
        if isinstance(value, (int, float)):
            values.append({
                "year": record.get("year"),
                "value": float(value),
            })
    return values


def add_finding(findings, severity, code, title, detail, evidence=None):
    findings.append({
        "severity": severity,
        "code": code,
        "title": title,
        "detail": detail,
        "evidence": evidence or [],
    })


def check_data_completeness(records, findings):
    expected = {(code, year) for code in COMPANY_NAMES for year in range(2021, 2026)}
    actual = {
        (str(item.get("company_code")), item.get("year"))
        for item in records
    }
    missing = sorted(expected - actual)
    if missing:
        add_finding(
            findings, "ERROR", "DATA_MISSING",
            "年度財務資料不完整",
            f"缺少 {len(missing)} 筆公司年度資料。",
            [f"{code} / {year}" for code, year in missing],
        )
    else:
        add_finding(
            findings, "PASS", "DATA_COMPLETE",
            "年度財務資料完整",
            "三家公司 2021–2025 年資料均存在。",
        )


def check_limitations(analysis, findings):
    limitations = analysis.get("limitations", [])
    peer_comparison = analysis.get("peer_comparison", [])

    has_peer_data = isinstance(peer_comparison, list) and len(peer_comparison) > 0
    for limitation in limitations:
        text = str(limitation)
        says_no_peer_metrics = (
            ("未提供" in text or "缺乏" in text or "沒有" in text)
            and ("競爭對手" in text or "同類指標" in text or "同業" in text)
        )
        if says_no_peer_metrics and has_peer_data:
            add_finding(
                findings, "ERROR", "LIMITATION_CONTRADICTION",
                "限制條件與報告內容矛盾",
                "報告宣稱缺少競爭對手同類指標，但 peer_comparison 已包含同業比較。請確認限制條件是否過時或描述錯誤。",
                [text, f"peer_comparison 項目數：{len(peer_comparison)}"],
            )


def check_turnover_risk_claims(analysis, records, findings):
    risks = analysis.get("risks", [])
    for risk in risks:
        finding_text = str(risk.get("finding", ""))
        evidence_text = str(risk.get("evidence", ""))
        combined = finding_text + " " + evidence_text

        mentions_bad_debt = any(word in combined for word in ["壞帳", "呆帳", "信用損失"])
        mentions_receivables_turnover = any(
            word in combined for word in ["應收帳款週轉率", "應收週轉率"]
        )

        if mentions_bad_debt and mentions_receivables_turnover:
            add_finding(
                findings, "WARNING", "BAD_DEBT_INFERENCE",
                "壞帳風險推論缺少直接證據",
                "應收帳款週轉率不能單獨證明壞帳風險增加。建議補充逾期應收帳款、備抵損失、信用減損或帳齡資料，否則應改成較保守的描述。",
                [finding_text, evidence_text],
            )

        # A 2022 low point should not be presented as a current deterioration
        # when the same metric recovered by 2025.
        if str(risk.get("affected_company", "")).upper() == "GIGABYTE":
            checks = [
                ("inventory_turnover", "存貨週轉率"),
                ("receivables_turnover", "應收帳款週轉率"),
            ]
            for metric_key, metric_label in checks:
                if metric_label not in combined:
                    continue
                series = metric_series(records, "2376", metric_key, "ratios")
                by_year = {point["year"]: point["value"] for point in series}
                if 2022 in by_year and 2025 in by_year and by_year[2025] > by_year[2022]:
                    add_finding(
                        findings, "WARNING", "HISTORICAL_LOW_WITH_RECOVERY",
                        f"技嘉{metric_label}使用歷史低點作為風險證據",
                        f"報告引用 2022 年低點，但 2025 年數值已高於 2022 年（{by_year[2022]:.2f} → {by_year[2025]:.2f}）。應明確交代後續恢復情況，避免讓讀者誤以為指標仍持續惡化。",
                        [finding_text, evidence_text],
                    )


def check_trend_wording(analysis, records, findings):
    """Flag strong continuous-trend wording when the underlying series is not monotonic."""
    trend_metrics = {
        "毛利率": ("gross_margin_percent", "performance", "2377"),
        "營業利益率": ("operating_margin_percent", "performance", "2377"),
        "淨利率": ("net_margin_percent", "performance", "2377"),
        "ROA": ("roa_percent", "ratios", "2377"),
        "ROE": ("roe_percent", "ratios", "2377"),
    }

    all_text = []

    def collect(value):
        if isinstance(value, dict):
            for child in value.values():
                collect(child)
        elif isinstance(value, list):
            for child in value:
                collect(child)
        elif isinstance(value, str):
            all_text.append(value)

    collect(analysis)
    joined = "\n".join(all_text)

    strong_decline_phrases = ["持續下降", "持續下滑", "逐年下降", "逐年下滑", "連年下滑"]
    if not any(phrase in joined for phrase in strong_decline_phrases):
        return

    for metric_label, (metric_key, section, company_code) in trend_metrics.items():
        if metric_label not in joined:
            continue
        series = metric_series(records, company_code, metric_key, section)
        values = [point["value"] for point in series]
        if len(values) < 3:
            continue
        is_monotonic_decreasing = all(
            values[index] <= values[index - 1]
            for index in range(1, len(values))
        )
        if not is_monotonic_decreasing:
            add_finding(
                findings, "WARNING", "TREND_WORDING_TOO_STRONG",
                f"{metric_label}趨勢措辭可能過強",
                f"文字使用「持續／逐年下降」等措辭，但 MSI 該指標並非每年都下降。建議改成「整體較 2021 年下降」或描述實際波動。",
                [f"年度數值：{[round(value, 4) for value in values]}"],
            )


def check_gigabyte_watchlist_context(analysis, records, findings):
    watchlist = analysis.get("watchlist", [])
    for item in watchlist:
        combined = str(item.get("item", "")) + " " + str(item.get("reason", ""))
        if "GIGABYTE" not in combined.upper() and "技嘉" not in combined:
            continue
        if not any(word in combined for word in ["恢復", "回升", "改善"]):
            continue
        series = metric_series(records, "2376", "inventory_turnover", "ratios")
        if len(series) >= 2:
            add_finding(
                findings, "PASS", "WATCHLIST_HAS_RECOVERY_CONTEXT",
                "技嘉觀察事項有交代後續恢復",
                "觀察事項提及 2022 年低點後的恢復情形，時間脈絡較完整。",
                [f"存貨週轉率年度數值：{[round(point['value'], 4) for point in series]}"],
            )


def main():
    report = load_json(REPORT_PATH)
    financial_data = load_json(DATA_PATH)

    analysis = report.get("analysis", {})
    records = financial_data.get("records", [])

    findings = []
    check_data_completeness(records, findings)
    check_limitations(analysis, findings)
    check_turnover_risk_claims(analysis, records, findings)
    check_trend_wording(analysis, records, findings)
    check_gigabyte_watchlist_context(analysis, records, findings)

    error_count = sum(item["severity"] == "ERROR" for item in findings)
    warning_count = sum(item["severity"] == "WARNING" for item in findings)
    pass_count = sum(item["severity"] == "PASS" for item in findings)

    if error_count:
        overall_status = "Needs Revision"
    elif warning_count:
        overall_status = "Review Recommended"
    else:
        overall_status = "Passed"

    result = {
        "reviewer": "Analysis Report Reviewer",
        "version": "1.0",
        "reviewed_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "source_report": str(REPORT_PATH.relative_to(ROOT)),
        "source_data": str(DATA_PATH.relative_to(ROOT)),
        "overall_status": overall_status,
        "summary": {
            "total_findings": len(findings),
            "passed": pass_count,
            "warnings": warning_count,
            "errors": error_count,
        },
        "findings": findings,
        "disclaimer": (
            "本工具以規則與財務資料進行初步檢查，無法完整理解所有語意、因果關係或產業背景。"
            "WARNING 與 ERROR 項目應由使用者人工確認；Passed 不代表整份報告已獲得事實查證。"
        ),
    }

    OUTPUT_PATH.parent.mkdir(parents=True, exist_ok=True)
    with OUTPUT_PATH.open("w", encoding="utf-8") as file:
        json.dump(result, file, ensure_ascii=False, indent=2)

    print("=" * 58)
    print("Company Analysis Agent - Analysis Report Reviewer V1")
    print("=" * 58)
    print(f"總檢查項目：{len(findings)}")
    print(f"通過：{pass_count}")
    print(f"警告：{warning_count}")
    print(f"錯誤：{error_count}")
    print(f"整體狀態：{overall_status}")
    print(f"報告位置：{OUTPUT_PATH}")

    for finding in findings:
        if finding["severity"] in ("WARNING", "ERROR"):
            print(f"\n[{finding['severity']}] {finding['title']}")
            print(finding["detail"])

    print("\n提醒：這是規則式初步審查，不是完整的語意事實查核。")


if __name__ == "__main__":
    main()
