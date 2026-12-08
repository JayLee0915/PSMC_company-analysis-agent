import json
import re
from pathlib import Path
from datetime import datetime
from math import isclose


# ============================================================
# 1. 路徑與基本設定
# ============================================================

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FINANCIAL_FILE = (
    PROJECT_ROOT / "frontend" / "public" / "data" / "annual_financial_data.json"
)

AI_REPORT_FILE = (
    PROJECT_ROOT / "backend" / "ai" / "analysis_results" / "stage_3_synthesis_v2.json"
)

OUTPUT_FILE = PROJECT_ROOT / "data" / "reports" / "financial_quality_report.json"

EXPECTED_COMPANIES = {
    "2377": {
        "name": "微星",
        "aliases": ["微星", "MSI"],
    },
    "2357": {
        "name": "華碩",
        "aliases": ["華碩", "ASUS"],
    },
    "2376": {
        "name": "技嘉",
        "aliases": ["技嘉", "GIGABYTE", "Gigabyte"],
    },
}

EXPECTED_YEARS = [2021, 2022, 2023, 2024, 2025]

# 比率重新計算時使用的容許誤差（百分點）
RATIO_TOLERANCE = 0.0001

# AI 報告數字與原始資料比對時的相對誤差
# 例如 2301.96431 億元可接受 2301.9 億元這類一位小數截位
NUMBER_RELATIVE_TOLERANCE = 0.0001
NUMBER_ABSOLUTE_TOLERANCE = 0.02


# ============================================================
# 2. JSON 讀寫
# ============================================================

def load_json(path):
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")

    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


# ============================================================
# 3. 財務資料整理
# ============================================================

def get_records(data):
    if isinstance(data, list):
        return data

    if isinstance(data, dict) and isinstance(data.get("records"), list):
        return data["records"]

    raise ValueError("財務 JSON 格式錯誤：找不到 records 清單。")


def get_metric(record, section, metric):
    section_data = record.get(section, {})
    if not isinstance(section_data, dict):
        return None

    value = section_data.get(metric)

    if isinstance(value, dict):
        return value.get("value")

    if isinstance(value, (int, float)):
        return value

    return None


def organize_records(records):
    organized = {}

    for record in records:
        code = str(record.get("company_code", ""))
        year = record.get("year")

        try:
            year = int(year)
        except (TypeError, ValueError):
            continue

        organized[(code, year)] = record

    return organized


def company_name(code):
    return EXPECTED_COMPANIES.get(code, {}).get("name", code)


# ============================================================
# 4. 品質檢查器
# ============================================================

class QualityChecker:
    def __init__(self):
        self.checks = []

    def add(self, category, status, message, details=None):
        self.checks.append({
            "category": category,
            "status": status,
            "message": message,
            "details": details or {},
        })

    def summary(self):
        passed = sum(x["status"] == "Passed" for x in self.checks)
        warnings = sum(x["status"] == "Warning" for x in self.checks)
        failed = sum(x["status"] == "Failed" for x in self.checks)

        if failed:
            overall_status = "Failed"
        elif warnings:
            overall_status = "Warning"
        else:
            overall_status = "Passed"

        return {
            "overall_status": overall_status,
            "total_checks": len(self.checks),
            "passed": passed,
            "warnings": warnings,
            "failed": failed,
        }


# ============================================================
# 5. 資料完整性
# ============================================================

def check_data_completeness(organized, checker):
    print("\n[1/5] 檢查財務資料完整性...")

    required_performance = [
        "revenue",
        "gross_profit",
        "operating_income",
        "net_income",
        "gross_margin_percent",
        "operating_margin_percent",
        "net_margin_percent",
    ]

    required_ratios = [
        "roa_percent",
        "roe_percent",
        "inventory_turnover",
        "receivables_turnover",
        "total_asset_turnover",
    ]

    for code, info in EXPECTED_COMPANIES.items():
        for year in EXPECTED_YEARS:
            record = organized.get((code, year))

            if record is None:
                checker.add(
                    "Data Completeness",
                    "Failed",
                    f"{info['name']} {year} 年缺少財務紀錄",
                )
                continue

            missing = []

            for metric in required_performance:
                if get_metric(record, "performance", metric) is None:
                    missing.append(f"performance.{metric}")

            for metric in required_ratios:
                if get_metric(record, "ratios", metric) is None:
                    missing.append(f"ratios.{metric}")

            if missing:
                checker.add(
                    "Data Completeness",
                    "Failed",
                    f"{info['name']} {year} 年缺少必要指標",
                    {"missing_metrics": missing},
                )
            else:
                checker.add(
                    "Data Completeness",
                    "Passed",
                    f"{info['name']} {year} 年資料完整",
                )


# ============================================================
# 6. 重新計算獲利率
# ============================================================

def check_profitability_ratios(organized, checker):
    print("[2/5] 重新計算獲利率...")

    metrics = [
        ("gross_margin_percent", "gross_profit", "毛利率"),
        ("operating_margin_percent", "operating_income", "營業利益率"),
        ("net_margin_percent", "net_income", "稅後淨利率"),
    ]

    for (code, year), record in organized.items():
        revenue = get_metric(record, "performance", "revenue")

        if revenue is None or revenue == 0:
            continue

        for ratio_name, numerator_name, label in metrics:
            numerator = get_metric(record, "performance", numerator_name)
            reported_ratio = get_metric(record, "performance", ratio_name)

            if numerator is None or reported_ratio is None:
                continue

            calculated_ratio = numerator / revenue * 100
            difference = abs(calculated_ratio - reported_ratio)

            if difference <= RATIO_TOLERANCE:
                checker.add(
                    "Ratio Validation",
                    "Passed",
                    f"{company_name(code)} {year} 年{label}計算正確",
                )
            else:
                checker.add(
                    "Ratio Validation",
                    "Failed",
                    f"{company_name(code)} {year} 年{label}計算不一致",
                    {
                        "reported": reported_ratio,
                        "recalculated": round(calculated_ratio, 6),
                        "difference_percentage_points": round(difference, 6),
                    },
                )


# ============================================================
# 7. 財務趨勢合理性
# ============================================================

def check_trends(organized, checker):
    print("[3/5] 檢查財務趨勢...")

    trend_metrics = [
        ("performance", "gross_margin_percent", "毛利率"),
        ("performance", "operating_margin_percent", "營業利益率"),
        ("performance", "net_margin_percent", "稅後淨利率"),
        ("ratios", "roa_percent", "ROA"),
        ("ratios", "roe_percent", "ROE"),
        ("ratios", "inventory_turnover", "存貨週轉率"),
        ("ratios", "receivables_turnover", "應收帳款週轉率"),
    ]

    for code, info in EXPECTED_COMPANIES.items():
        for section, metric, label in trend_metrics:
            values = []

            for year in EXPECTED_YEARS:
                record = organized.get((code, year))
                values.append(
                    get_metric(record, section, metric) if record else None
                )

            if any(value is None for value in values):
                checker.add(
                    "Trend Validation",
                    "Warning",
                    f"{info['name']} {label} 年度趨勢資料不完整，略過檢查",
                )
                continue

            first_value = values[0]
            last_value = values[-1]

            if last_value < first_value:
                direction = "下降"
            elif last_value > first_value:
                direction = "上升"
            else:
                direction = "持平"

            checker.add(
                "Trend Validation",
                "Passed",
                f"{info['name']} {label} 2021 至 2025 年整體{direction}",
                {
                    "yearly_values": {
                        str(year): value
                        for year, value in zip(EXPECTED_YEARS, values)
                    },
                    "start_value": first_value,
                    "end_value": last_value,
                    "direction": direction,
                    "note": "此處比較期間起點與終點，不代表每一年都沿相同方向變化。",
                },
            )


# ============================================================
# 8. AI 報告文字與數字擷取
# ============================================================

def walk_text(value, path="analysis"):
    """遞迴取得 AI 報告中的文字，同時保留 JSON 欄位路徑。"""
    if isinstance(value, str):
        yield path, value

    elif isinstance(value, list):
        for index, item in enumerate(value):
            yield from walk_text(item, f"{path}[{index}]")

    elif isinstance(value, dict):
        for key, item in value.items():
            yield from walk_text(item, f"{path}.{key}")


def normalize_company_mentions(text):
    found = []

    for code, info in EXPECTED_COMPANIES.items():
        if any(alias.lower() in text.lower() for alias in info["aliases"]):
            found.append(code)

    return found


def detect_metric(text):
    """
    以常見中英文指標名稱辨識句子主題。
    若句子沒有明確指標名稱，回傳 None，不猜測。
    """
    patterns = [
        (r"營收|營業收入|revenue", "revenue"),
        (r"毛利率|gross margin", "gross_margin_percent"),
        (r"營業利益率|營業利潤率|operating margin", "operating_margin_percent"),
        (r"淨利率|稅後淨利率|net margin", "net_margin_percent"),
        (r"基本每股盈餘|每股盈餘|EPS", "basic_eps"),
        (r"資產報酬率|ROA", "roa_percent"),
        (r"股東權益報酬率|ROE", "roe_percent"),
        (r"存貨週轉率|庫存週轉率|inventory turnover", "inventory_turnover"),
        (r"應收帳款週轉率|receivables turnover", "receivables_turnover"),
        (r"總資產週轉率|total asset turnover", "total_asset_turnover"),
    ]

    for pattern, metric in patterns:
        if re.search(pattern, text, flags=re.IGNORECASE):
            return metric

    return None


def number_matches(actual, expected):
    if actual is None or expected is None:
        return False

    tolerance = max(
        NUMBER_ABSOLUTE_TOLERANCE,
        abs(float(expected)) * NUMBER_RELATIVE_TOLERANCE,
    )

    if abs(float(actual) - float(expected)) <= tolerance:
        return True

    # 接受常見的一位或兩位小數四捨五入／截位
    for digits in (0, 1, 2):
        rounded = round(float(expected), digits)
        truncated = (
            int(float(expected) * (10 ** digits)) / (10 ** digits)
        )

        if abs(float(actual) - rounded) <= tolerance:
            return True

        if abs(float(actual) - truncated) <= tolerance:
            return True

    return False


def metric_candidates(record, metric):
    if metric in {
        "revenue",
        "gross_margin_percent",
        "operating_margin_percent",
        "net_margin_percent",
        "basic_eps",
    }:
        value = get_metric(record, "performance", metric)
        section = "performance"
    else:
        value = get_metric(record, "ratios", metric)
        section = "ratios"

    if value is None:
        return []

    candidates = [float(value)]

    # 營收原始單位是新台幣仟元，AI 報告常以億元呈現
    if metric == "revenue":
        candidates.append(float(value) / 100000)

    return candidates


def validate_contextual_numbers(report, organized, checker):
    print("[4/5] 檢查 AI 報告的公司、年度與指標歸屬...")

    # 擷取數字，但避免把一般年份當成財務數值
    number_pattern = r"(?<![A-Za-z])\d[\d,]*(?:\.\d+)?"

    checked = 0
    verified = 0
    review_items = []
    unsupported_items = []

    analysis = report.get("analysis", report)

    for path, text in walk_text(analysis):
        companies = normalize_company_mentions(text)
        metric = detect_metric(text)

        year_matches = [
            int(x)
            for x in re.findall(r"\b(?:2021|2022|2023|2024|2025)\b", text)
        ]
        years = sorted(set(year_matches))

        # 只有同一句／同一文字欄位明確指出公司、年度、指標時才做精確核對
        if len(companies) != 1 or len(years) != 1 or metric is None:
            continue

        code = companies[0]
        year = years[0]
        record = organized.get((code, year))

        if record is None:
            review_items.append({
                "path": path,
                "text": text,
                "reason": "找不到對應的公司年度財務資料",
            })
            continue

        expected_values = metric_candidates(record, metric)
        if not expected_values:
            review_items.append({
                "path": path,
                "text": text,
                "reason": f"該公司年度沒有 {metric} 數值",
            })
            continue

        numbers = re.findall(number_pattern, text)

        for raw in numbers:
            try:
                number = float(raw.replace(",", ""))
            except ValueError:
                continue

            if number.is_integer() and 1900 <= number <= 2100:
                continue

            checked += 1

            if any(number_matches(number, expected) for expected in expected_values):
                verified += 1
            else:
                unsupported_items.append({
                    "path": path,
                    "company": EXPECTED_COMPANIES[code]["name"],
                    "year": year,
                    "metric": metric,
                    "reported_number": number,
                    "source_values": expected_values,
                    "text": text,
                })

    if unsupported_items:
        checker.add(
            "AI Contextual Number Validation",
            "Warning",
            "部分明確標示公司、年度與指標的數字，無法與來源資料吻合",
            {
                "unsupported_items": unsupported_items,
                "checked_numbers": checked,
                "verified_numbers": verified,
            },
        )
    else:
        checker.add(
            "AI Contextual Number Validation",
            "Passed",
            "所有可明確辨識公司、年度與指標的數字均未發現不一致",
            {
                "checked_numbers": checked,
                "verified_numbers": verified,
            },
        )

    if review_items:
        checker.add(
            "AI Contextual Review",
            "Warning",
            "部分文字缺少明確的公司、年度或指標，無法自動完成歸屬驗證",
            {
                "review_count": len(review_items),
                "examples": review_items[:20],
                "note": "這代表需要人工確認，不代表內容一定錯誤。",
            },
        )
    else:
        checker.add(
            "AI Contextual Review",
            "Passed",
            "沒有發現需要額外列入人工確認的文字片段",
        )


# ============================================================
# 9. 整體報告
# ============================================================

def main():
    print("=" * 60)
    print("Company Analysis Agent - Financial Quality Checker V2")
    print("=" * 60)

    financial_data = load_json(FINANCIAL_FILE)
    ai_report = load_json(AI_REPORT_FILE)

    records = get_records(financial_data)
    organized = organize_records(records)

    checker = QualityChecker()

    check_data_completeness(organized, checker)
    check_profitability_ratios(organized, checker)
    check_trends(organized, checker)
    validate_contextual_numbers(ai_report, organized, checker)

    report = {
        "version": "2.0",
        "generated_at": datetime.now().isoformat(timespec="seconds"),
        "source_files": [
            str(FINANCIAL_FILE.relative_to(PROJECT_ROOT)),
            str(AI_REPORT_FILE.relative_to(PROJECT_ROOT)),
        ],
        "summary": checker.summary(),
        "checks": checker.checks,
        "methodology": [
            "完整性檢查涵蓋三家公司及 2021 至 2025 年。",
            "獲利率由原始金額重新計算。",
            "趨勢檢查比較五年資料，並明確註明起點與終點比較不代表逐年同向。",
            "AI 數字只有在同一文字片段能辨識唯一公司、唯一年度及明確指標時，才進行精確核對。",
            "營收同時接受新台幣仟元及億元表示方式。",
            "數字比對接受合理的小數四捨五入及截位。",
        ],
        "limitations": [
            "AI 報告若把公司、年度、指標分散在不同段落，現階段可能無法自動建立正確關聯。",
            "文字語意中的「改善」、「惡化」、「持續下降」仍需要更進階的語意分析；本版本不會僅憑歷史低點推斷持續趨勢。",
            "數字通過核對不代表整段商業解讀必然正確。",
            "未能自動辨識的文字會列為人工確認，不應直接視為錯誤。",
        ],
    }

    save_json(OUTPUT_FILE, report)

    summary = report["summary"]

    print("\n" + "=" * 60)
    print("品質檢查完成")
    print("=" * 60)
    print(f"總檢查數：{summary['total_checks']}")
    print(f"通過：{summary['passed']}")
    print(f"警告：{summary['warnings']}")
    print(f"失敗：{summary['failed']}")
    print(f"整體狀態：{summary['overall_status']}")
    print(f"\n報告位置：{OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
