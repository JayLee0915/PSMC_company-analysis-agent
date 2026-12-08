
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INCOME_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "quarterly_income_statements.json"
)

BALANCE_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "balance_sheets.json"
)

OUTPUT_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "financial_ratios.json"


def load_income_records():
    data = json.loads(INCOME_FILE.read_text(encoding="utf-8"))
    return data["records"]


def load_balance_records():
    return json.loads(BALANCE_FILE.read_text(encoding="utf-8"))


def get_value(items, account_name, field="value"):
    """使用完整科目名稱取得數值，不把缺漏資料當成零。"""

    matches = [
        item for item in items
        if item.get("account") == account_name
    ]

    if not matches:
        return None

    return matches[0].get(field)


def calculate_percentage(numerator, denominator):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return round(numerator / denominator * 100, 2)


def calculate_ratio(numerator, denominator):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return round(numerator / denominator, 2)


def build_income_index(records):
    index = {}

    for record in records:
        key = (
            record["company_code"],
            record["year"],
            record["quarter"],
        )
        index[key] = record

    return index


def calculate_record(income_record, balance_record):
    income_items = income_record["items"]
    balance_items = balance_record["items"]

    # 損益表：使用已轉換的單季數值
    revenue = get_value(
        income_items, "營業收入合計", "quarterly_value"
    )

    gross_profit = get_value(
        income_items, "營業毛利（毛損）", "quarterly_value"
    )

    operating_income = get_value(
        income_items, "營業利益（損失）", "quarterly_value"
    )

    net_income = get_value(
        income_items, "本期淨利（淨損）", "quarterly_value"
    )

    # 資產負債表：使用期末數值
    current_assets = get_value(
        balance_items, "流動資產合計"
    )

    current_liabilities = get_value(
        balance_items, "流動負債合計"
    )

    inventory = get_value(
        balance_items, "存貨"
    )

    prepaid_expenses = get_value(
        balance_items, "預付款項"
    )

    total_assets = get_value(
        balance_items, "資產總額"
    )

    total_liabilities = get_value(
        balance_items, "負債總額"
    )

    # 速動資產：流動資產扣除存貨及預付款項
    quick_assets = None

    if current_assets is not None and inventory is not None:
        if prepaid_expenses is not None:
            quick_assets = (
                current_assets - inventory - prepaid_expenses
            )

    ratios = {
        "gross_margin_percent": calculate_percentage(
            gross_profit, revenue
        ),

        "operating_margin_percent": calculate_percentage(
            operating_income, revenue
        ),

        "net_profit_margin_percent": calculate_percentage(
            net_income, revenue
        ),

        "current_ratio": calculate_ratio(
            current_assets, current_liabilities
        ),

        "quick_ratio": calculate_ratio(
            quick_assets, current_liabilities
        ),

        "debt_ratio_percent": calculate_percentage(
            total_liabilities, total_assets
        ),
    }

    return {
        "company_code": income_record["company_code"],
        "company_name": income_record["company_name"],
        "year": income_record["year"],
        "quarter": income_record["quarter"],
        "period": income_record["period"],
        "source": "MOPS",
        "ratios": ratios,
        "status": {
            name: "Calculated" if value is not None else "Unavailable"
            for name, value in ratios.items()
        },
        "notes": {
            "income_basis": "單季",
            "balance_sheet_basis": "期末時點",
            "quick_ratio_formula": "（流動資產－存貨－預付款項）÷ 流動負債",
        },
    }


def main():
    print("開始讀取財務資料...")

    income_records = load_income_records()
    balance_records = load_balance_records()

    income_index = build_income_index(income_records)

    results = []

    for balance_record in balance_records:
        key = (
            balance_record["company_code"],
            balance_record["year"],
            balance_record["quarter"],
        )

        income_record = income_index.get(key)

        if income_record is None:
            print(f"找不到對應損益表：{key}")
            continue

        result = calculate_record(
            income_record,
            balance_record,
        )

        results.append(result)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    OUTPUT_FILE.write_text(
        json.dumps(results, ensure_ascii=False, indent=2),
        encoding="utf-8",
    )

    print("\n========== 財務比率計算結果 ==========")
    print(f"成功配對財報：{len(results)} / 60")

    for company_code in ["2357", "2376", "2377"]:
        company_records = [
            item for item in results
            if item["company_code"] == company_code
        ]

        print(f"{company_code}：{len(company_records)} 筆")

    available = sum(
        1
        for record in results
        for value in record["ratios"].values()
        if value is not None
    )

    unavailable = len(results) * 6 - available

    print(f"成功計算指標：{available}")
    print(f"無法計算指標：{unavailable}")
    print(f"\n輸出位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
