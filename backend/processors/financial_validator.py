
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "income_statements.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "financial_validation.json"

# 財報金額單位為新台幣仟元
TOLERANCE = 1


def get_account_value(items, account_name):
    """依照科目名稱取得數值。"""

    for item in items:
        if item["account"].strip() == account_name:
            return item["value"]

    return None


def check_equation(items, name, left, right, expected):
    """
    檢查：
    left + right = expected

    right 可以是負數。
    """

    left_value = get_account_value(items, left)
    right_value = get_account_value(items, right)
    expected_value = get_account_value(items, expected)

    if (
        left_value is None
        or right_value is None
        or expected_value is None
    ):
        return {
            "check": name,
            "status": "Skipped",
            "reason": "缺少必要財務科目",
        }

    calculated = left_value + right_value
    difference = calculated - expected_value

    passed = abs(difference) <= TOLERANCE

    return {
        "check": name,
        "status": "Passed" if passed else "Failed",
        "calculated_value": calculated,
        "reported_value": expected_value,
        "difference": difference,
    }


def validate_record(record):
    """驗證單份損益表的會計數字關係。"""

    items = record["items"]

    checks = []

    # 1. 營業收入 - 營業成本 = 營業毛利
    revenue = get_account_value(items, "營業收入合計")
    cost = get_account_value(items, "營業成本合計")
    gross_profit = get_account_value(items, "營業毛利（毛損）")

    if None in (revenue, cost, gross_profit):
        checks.append({
            "check": "營業收入與營業毛利",
            "status": "Skipped",
            "reason": "缺少必要財務科目",
        })
    else:
        calculated = revenue - cost
        difference = calculated - gross_profit

        checks.append({
            "check": "營業收入 - 營業成本 = 營業毛利",
            "status": (
                "Passed"
                if abs(difference) <= TOLERANCE
                else "Failed"
            ),
            "calculated_value": calculated,
            "reported_value": gross_profit,
            "difference": difference,
        })

    # 2. 營業毛利 - 未實現銷貨損益 = 營業毛利淨額
    unrealized = get_account_value(items, "未實現銷貨（損）益")
    net_gross_profit = get_account_value(
        items, "營業毛利（毛損）淨額"
    )

    if None in (gross_profit, unrealized, net_gross_profit):
        checks.append({
            "check": "營業毛利與未實現銷貨損益",
            "status": "Skipped",
            "reason": "缺少必要財務科目",
        })
    else:
        calculated = gross_profit - unrealized
        difference = calculated - net_gross_profit

        checks.append({
            "check": "營業毛利 - 未實現銷貨損益 = 營業毛利淨額",
            "status": (
                "Passed"
                if abs(difference) <= TOLERANCE
                else "Failed"
            ),
            "calculated_value": calculated,
            "reported_value": net_gross_profit,
            "difference": difference,
        })

    # 3. 營業毛利淨額 - 營業費用 = 營業利益
    operating_expenses = get_account_value(items, "營業費用合計")
    operating_income = get_account_value(items, "營業利益（損失）")

    if None in (net_gross_profit, operating_expenses, operating_income):
        checks.append({
            "check": "營業毛利淨額與營業利益",
            "status": "Skipped",
            "reason": "缺少必要財務科目",
        })
    else:
        calculated = net_gross_profit - operating_expenses
        difference = calculated - operating_income

        checks.append({
            "check": "營業毛利淨額 - 營業費用 = 營業利益",
            "status": (
                "Passed"
                if abs(difference) <= TOLERANCE
                else "Failed"
            ),
            "calculated_value": calculated,
            "reported_value": operating_income,
            "difference": difference,
        })

    # 4. 營業利益 + 營業外收入及支出 = 稅前淨利
    checks.append(
        check_equation(
            items,
            "營業利益 + 營業外收支 = 稅前淨利",
            "營業利益（損失）",
            "營業外收入及支出合計",
            "稅前淨利（淨損）",
        )
    )

    # 5. 稅前淨利 - 所得稅費用 = 繼續營業單位本期淨利
    pretax = get_account_value(items, "稅前淨利（淨損）")
    tax = get_account_value(items, "所得稅費用（利益）合計")
    continuing_income = get_account_value(
        items, "繼續營業單位本期淨利（淨損）"
    )

    if None in (pretax, tax, continuing_income):
        checks.append({
            "check": "稅前淨利與繼續營業單位淨利",
            "status": "Skipped",
            "reason": "缺少必要財務科目",
        })
    else:
        calculated = pretax - tax
        difference = calculated - continuing_income

        checks.append({
            "check": "稅前淨利 - 所得稅 = 繼續營業單位淨利",
            "status": (
                "Passed"
                if abs(difference) <= TOLERANCE
                else "Failed"
            ),
            "calculated_value": calculated,
            "reported_value": continuing_income,
            "difference": difference,
        })

    # 6. 繼續營業單位淨利 + 停業單位損益 = 本期淨利
    checks.append(
        check_equation(
            items,
            "繼續營業單位淨利 + 停業單位損益 = 本期淨利",
            "繼續營業單位本期淨利（淨損）",
            "停業單位損益合計",
            "本期淨利（淨損）",
        )
    )

    passed = sum(1 for c in checks if c["status"] == "Passed")
    failed = sum(1 for c in checks if c["status"] == "Failed")
    skipped = sum(1 for c in checks if c["status"] == "Skipped")

    return {
        "company_code": record["company_code"],
        "company_name": record["company_name"],
        "period": record["period"],
        "status": (
            "Passed" if failed == 0 and skipped == 0
            else "Review Required" if failed > 0
            else "Incomplete"
        ),
        "passed_count": passed,
        "failed_count": failed,
        "skipped_count": skipped,
        "checks": checks,
    }


def main():
    if not INPUT_FILE.exists():
        print("找不到損益表 JSON，請先執行 mops_parser.py")
        return

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    results = []

    print("開始驗證財務資料...\n")

    for record in data["records"]:
        result = validate_record(record)
        results.append(result)

        print(
            f"[{result['status']}] "
            f"{result['company_name']} {result['period']} "
            f"| 通過 {result['passed_count']} "
            f"| 失敗 {result['failed_count']} "
            f"| 略過 {result['skipped_count']}"
        )

    total_passed = sum(r["passed_count"] for r in results)
    total_failed = sum(r["failed_count"] for r in results)
    total_skipped = sum(r["skipped_count"] for r in results)

    output = {
        "source_file": "income_statements.json",
        "record_count": len(results),
        "total_passed": total_passed,
        "total_failed": total_failed,
        "total_skipped": total_skipped,
        "records": results,
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with OUTPUT_FILE.open("w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    print("\n========== 驗證總結 ==========")
    print(f"財報數量：{len(results)}")
    print(f"通過項目：{total_passed}")
    print(f"失敗項目：{total_failed}")
    print(f"略過項目：{total_skipped}")
    print(f"結果位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
