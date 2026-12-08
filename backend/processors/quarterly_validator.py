
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "quarterly_income_statements.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "quarterly_validation.json"

with open(INPUT_FILE, "r", encoding="utf-8") as file:
    data = json.load(file)

records = data["records"]

def get_value(items, account_name):
    """依照完整科目名稱取得單季數值"""
    for item in items:
        if item.get("account") == account_name:
            return item.get("quarterly_value")
    return None

def get_gross_profit(items):
    """
    優先使用營業毛利淨額。
    若報表沒有該科目，才使用一般營業毛利。
    """
    net_gross = get_value(items, "營業毛利（毛損）淨額")

    if net_gross is not None:
        return net_gross, "營業毛利（毛損）淨額"

    gross = get_value(items, "營業毛利（毛損）")

    if gross is not None:
        return gross, "營業毛利（毛損）"

    return None, None

def validate_formula(name, left, right, expected):
    if left is None or right is None or expected is None:
        return {
            "check": name,
            "status": "Skipped",
            "difference": None,
            "reason": "缺少必要財務科目"
        }

    difference = round(left + right - expected, 4)

    return {
        "check": name,
        "status": "Passed" if abs(difference) < 1 else "Failed",
        "difference": difference,
        "reason": None
    }

results = []

for record in records:
    items = record["items"]

    revenue = get_value(items, "營業收入合計")
    cost = get_value(items, "營業成本合計")

    gross_profit, gross_profit_account = get_gross_profit(items)

    operating_expenses = get_value(items, "營業費用合計")
    operating_income = get_value(items, "營業利益（損失）")
    non_operating = get_value(items, "營業外收入及支出合計")
    pretax_income = get_value(items, "稅前淨利（淨損）")
    tax = get_value(items, "所得稅費用（利益）合計")
    continuing_income = get_value(items, "繼續營業單位淨利（淨損）")

    checks = [
        validate_formula(
            "營業收入 - 營業成本 = 營業毛利",
            revenue,
            -cost if cost is not None else None,
            get_value(items, "營業毛利（毛損）")
        ),
        validate_formula(
            f"{gross_profit_account or '營業毛利'} - 營業費用 = 營業利益",
            gross_profit,
            -operating_expenses if operating_expenses is not None else None,
            operating_income
        ),
        validate_formula(
            "營業利益 + 營業外收入及支出 = 稅前淨利",
            operating_income,
            non_operating,
            pretax_income
        ),
        validate_formula(
            "稅前淨利 - 所得稅費用 = 繼續營業單位淨利",
            pretax_income,
            -tax if tax is not None else None,
            continuing_income
        )
    ]

    results.append({
        "company_code": record["company_code"],
        "company_name": record["company_name"],
        "period": record["period"],
        "gross_profit_account_used": gross_profit_account,
        "checks": checks
    })

all_checks = [
    check
    for record in results
    for check in record["checks"]
]

summary = {
    "record_count": len(records),
    "total_checks": len(all_checks),
    "passed": sum(x["status"] == "Passed" for x in all_checks),
    "failed": sum(x["status"] == "Failed" for x in all_checks),
    "skipped": sum(x["status"] == "Skipped" for x in all_checks)
}

output = {
    "summary": summary,
    "results": results
}

OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
    json.dump(output, file, ensure_ascii=False, indent=2)

print("季度財報驗證完成")
print("-" * 35)
print(f"財報數量：{summary['record_count']}")
print(f"驗證項目：{summary['total_checks']}")
print(f"通過：{summary['passed']}")
print(f"失敗：{summary['failed']}")
print(f"跳過：{summary['skipped']}")
print(f"輸出位置：{OUTPUT_FILE}")