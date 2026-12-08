
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = PROJECT_ROOT / "data" / "processed" / "balance_sheets.json"
OUTPUT_FILE = PROJECT_ROOT / "data" / "processed" / "balance_validation.json"

# 單位為新台幣仟元，允許 1 仟元的微小誤差。
TOLERANCE = 1


def get_account_value(items, account_name):
    """依照完整科目名稱取得數值，不將缺漏資料當成零。"""

    matches = [
        item for item in items
        if item.get("account") == account_name
    ]

    if not matches:
        return None

    return matches[0].get("value")


def validate_equation(name, left, right):
    """驗證等式左右兩側是否相符。"""

    if left is None or right is None:
        return {
            "equation": name,
            "status": "Skipped",
            "reason": "缺少必要財務科目",
            "left_value": left,
            "right_value": right,
            "difference": None,
        }

    difference = left - right

    if abs(difference) <= TOLERANCE:
        status = "Passed"
    else:
        status = "Failed"

    return {
        "equation": name,
        "status": status,
        "reason": None,
        "left_value": left,
        "right_value": right,
        "difference": difference,
    }


def validate_record(record):
    """驗證單一資產負債表。"""

    items = record.get("items", [])

    total_assets = get_account_value(items, "資產總額")
    total_liabilities = get_account_value(items, "負債總額")
    total_equity = get_account_value(items, "權益總額")
    total_liabilities_equity = get_account_value(
        items, "負債及權益總計"
    )

    liabilities_plus_equity = None

    if total_liabilities is not None and total_equity is not None:
        liabilities_plus_equity = total_liabilities + total_equity

    checks = [
        validate_equation(
            "資產總額 = 負債總額 + 權益總額",
            total_assets,
            liabilities_plus_equity,
        ),
        validate_equation(
            "資產總額 = 負債及權益總計",
            total_assets,
            total_liabilities_equity,
        ),
    ]

    return {
        "company_code": record.get("company_code"),
        "company_name": record.get("company_name"),
        "period": record.get("period"),
        "checks": checks,
    }


def main():
    if not INPUT_FILE.exists():
        print(f"找不到輸入檔案：{INPUT_FILE}")
        return

    records = json.loads(INPUT_FILE.read_text(encoding="utf-8"))

    results = []

    for record in records:
        results.append(validate_record(record))

    passed = 0
    failed = 0
    skipped = 0

    for result in results:
        for check in result["checks"]:
            if check["status"] == "Passed":
                passed += 1
            elif check["status"] == "Failed":
                failed += 1
            else:
                skipped += 1

    OUTPUT_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("========== 資產負債表驗證結果 ==========")
    print(f"財報數量：{len(records)}")
    print(f"驗證項目：{passed + failed + skipped}")
    print(f"Passed：{passed}")
    print(f"Failed：{failed}")
    print(f"Skipped：{skipped}")

    if failed:
        print("\n========== 驗證失敗清單 ==========")

        for result in results:
            for check in result["checks"]:
                if check["status"] == "Failed":
                    print(
                        f"{result['company_code']} "
                        f"{result['period']} | "
                        f"{check['equation']} | "
                        f"差異：{check['difference']}"
                    )

    print(f"\n結果已儲存至：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
