"""
Company Analysis Agent - Report Revision
Stage 5.1: Apply targeted, conservative revisions to Stage 3 analysis.
No AI API call. Original Stage 3 V2 file is never overwritten.
"""

import copy
import json
from datetime import datetime
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
SOURCE_REPORT = ROOT / "backend" / "ai" / "analysis_results" / "stage_3_synthesis_v2.json"
REVIEW_REPORT = ROOT / "data" / "reports" / "analysis_review_report.json"
OUTPUT_REPORT = ROOT / "backend" / "ai" / "analysis_results" / "stage_3_synthesis_v3.json"
FINANCIAL_DATA = ROOT / "frontend" / "public" / "data" / "annual_financial_data.json"


def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"找不到必要檔案：{path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def get_metric(records, code, year, section, key):
    for record in records:
        if str(record.get("company_code")) == str(code) and record.get("year") == year:
            item = record.get(section, {}).get(key)
            if isinstance(item, dict):
                return item.get("value")
            return item
    return None


def format_number(value, digits=2):
    return f"{value:.{digits}f}" if isinstance(value, (int, float)) else "資料缺漏"


def revise_limitations(analysis, log):
    revised = []
    changed = False

    for item in analysis.get("limitations", []):
        text = str(item)
        contradicts_peer_comparison = (
            ("未提供" in text or "缺乏" in text or "沒有" in text)
            and ("競爭對手" in text or "同類指標" in text or "同業" in text)
        )

        if contradicts_peer_comparison:
            revised.append(
                "雖已比較 MSI、ASUS 與 GIGABYTE 的部分財務指標，但尚未納入更廣泛的產業平均值及其他同業樣本，因此仍無法完整評估三家公司相對於整體產業的競爭力。"
            )
            changed = True
            log.append({
                "issue": "LIMITATION_CONTRADICTION",
                "action": "改寫限制條件，區分三家公司彼此比較與整體產業基準比較。",
            })
        else:
            revised.append(item)

    analysis["limitations"] = revised
    if not changed:
        log.append({
            "issue": "LIMITATION_CONTRADICTION",
            "action": "未發現需要修正的同業比較限制文字。",
        })


def revise_gigabyte_risks(analysis, records, log):
    risks = analysis.get("risks", [])
    revised_risks = []

    inv_2022 = get_metric(records, "2376", 2022, "ratios", "inventory_turnover")
    inv_2025 = get_metric(records, "2376", 2025, "ratios", "inventory_turnover")
    ar_2022 = get_metric(records, "2376", 2022, "ratios", "receivables_turnover")
    ar_2025 = get_metric(records, "2376", 2025, "ratios", "receivables_turnover")

    for risk in risks:
        item = copy.deepcopy(risk)
        company = str(item.get("affected_company", "")).upper()
        finding = str(item.get("finding", ""))
        evidence = str(item.get("evidence", ""))

        is_gigabyte = company == "GIGABYTE"
        mentions_receivables = "應收帳款週轉率" in finding or "應收帳款週轉率" in evidence
        mentions_inventory = "存貨週轉率" in finding or "存貨週轉率" in evidence
        mentions_bad_debt = any(word in finding + evidence for word in ["壞帳", "呆帳", "信用損失"])

        if is_gigabyte and mentions_receivables and mentions_bad_debt:
            item["finding"] = "應收帳款週轉率曾於 2022 年下降，後續已回升，仍需持續觀察"
            item["evidence"] = (
                f"應收帳款週轉率由 2022 年 {format_number(ar_2022)} 次回升至 "
                f"2025 年 {format_number(ar_2025)} 次。此指標可反映應收帳款周轉情形，"
                "但單憑週轉率不足以判定壞帳風險；仍需搭配應收帳款帳齡、逾期款項及備抵損失資料。"
            )
            log.append({
                "issue": "BAD_DEBT_INFERENCE",
                "action": "移除週轉率直接證明壞帳風險的推論，改為觀察事項並補充資料限制。",
            })
            log.append({
                "issue": "HISTORICAL_LOW_WITH_RECOVERY",
                "action": "補上技嘉應收帳款週轉率 2022 至 2025 年的恢復脈絡。",
            })

        elif is_gigabyte and mentions_inventory:
            item["finding"] = "存貨週轉率曾於 2022 年下降，後續已回升，仍需持續觀察"
            item["evidence"] = (
                f"存貨週轉率由 2022 年 {format_number(inv_2022)} 次回升至 "
                f"2025 年 {format_number(inv_2025)} 次，顯示 2022 年低點後已有改善。"
                "仍可持續追蹤後續變化，但不宜將 2022 年低點描述為目前持續惡化。"
            )
            log.append({
                "issue": "HISTORICAL_LOW_WITH_RECOVERY",
                "action": "補上技嘉存貨週轉率 2022 至 2025 年的恢復脈絡。",
            })

        revised_risks.append(item)

    analysis["risks"] = revised_risks


def main():
    source = load_json(SOURCE_REPORT)
    review = load_json(REVIEW_REPORT)
    financial = load_json(FINANCIAL_DATA)

    if not isinstance(source.get("analysis"), dict):
        raise ValueError("Stage 3 報告缺少 analysis 物件。")

    result = copy.deepcopy(source)
    records = financial.get("records", [])
    revision_log = []

    revise_limitations(result["analysis"], revision_log)
    revise_gigabyte_risks(result["analysis"], records, revision_log)

    result["stage"] = "stage_3_synthesis_revised"
    result["revision"] = {
        "version": "3.0",
        "revised_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "method": "deterministic_targeted_revision",
        "based_on_review": str(REVIEW_REPORT.relative_to(ROOT)),
        "review_status_before_revision": review.get("overall_status"),
        "changes": revision_log,
        "note": (
            "本次僅修正審查器已指出的限制條件矛盾、歷史低點時間脈絡與壞帳推論。"
            "未重新生成其他分析內容；修正後仍須重新執行品質檢查與報告審查。"
        ),
    }

    save_json(OUTPUT_REPORT, result)

    print("=" * 58)
    print("Company Analysis Agent - Report Revision V1")
    print("=" * 58)
    print(f"原始報告：{SOURCE_REPORT}")
    print(f"審查結果：{review.get('overall_status', 'Unknown')}")
    print(f"修正項目：{len(revision_log)}")
    for entry in revision_log:
        print(f"- {entry['issue']}: {entry['action']}")
    print(f"\n新報告已輸出：{OUTPUT_REPORT}")
    print("原始 stage_3_synthesis_v2.json 未被修改。")


if __name__ == "__main__":
    main()
