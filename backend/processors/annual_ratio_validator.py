
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INCOME_FILE = PROJECT_ROOT / "data" / "processed" / "quarterly_income_statements.json"
BALANCE_FILE = PROJECT_ROOT / "data" / "processed" / "balance_sheets.json"
RATIO_FILE = PROJECT_ROOT / "data" / "processed" / "annual_financial_ratios.json"

TOLERANCE = 0.0002

FLOW_ACCOUNTS = {
    "revenue": "營業收入合計",
    "cost": "營業成本合計",
    "net_income": "本期淨利（淨損）",
}

BALANCE_ACCOUNTS = {
    "assets": "資產總額",
    "equity": "權益總額",
    "inventory": "存貨",
    "receivables": "應收帳款淨額",
}

METRIC_FORMULAS = {
    "roa_percent": "全年淨利 / 平均總資產 × 100",
    "roe_percent": "全年淨利 / 平均權益 × 100",
    "inventory_turnover": "全年營業成本 / 平均存貨",
    "receivables_turnover": "全年營收 / 平均應收帳款",
    "total_asset_turnover": "全年營收 / 平均總資產",
}


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_records(data):
    if isinstance(data, dict):
        return data.get("records", [])
    return data


def get_value(items, account, field):
    for item in items:
        if item.get("account") == account:
            value = item.get(field)

            if value is None:
                return None

            return float(value)

    return None


def average(a, b):
    if a is None or b is None:
        return None
    return (a + b) / 2


def calculate(numerator, denominator, percentage=False):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    result = numerator / denominator

    if percentage:
        result *= 100

    return result


def main():
    income_data = load_json(INCOME_FILE)
    balance_data = load_json(BALANCE_FILE)
    ratio_data = load_json(RATIO_FILE)

    income_records = get_records(income_data)
    balance_records = get_records(balance_data)
    annual_records = ratio_data.get("records", [])

    income_map = {}
    for record in income_records:
        key = (
            str(record["company_code"]),
            int(record["year"]),
            int(record["quarter"]),
        )
        income_map[key] = record

    balance_map = {}
    for record in balance_records:
        key = (
            str(record["company_code"]),
            int(record["year"]),
            int(record["quarter"]),
        )
        balance_map[key] = record

    passed = 0
    failed = 0
    skipped = 0

    print("\n========== 年度財務比率驗證 ==========")

    for annual_record in annual_records:
        code = str(annual_record["company_code"])
        year = int(annual_record["year"])

        quarterly = [
            income_map.get((code, year, q))
            for q in range(1, 5)
        ]

        beginning = balance_map.get((code, year - 1, 4))
        ending = balance_map.get((code, year, 4))

        if any(record is None for record in quarterly):
            print(f"[跳過] {code} {year}：損益表季度資料不完整")
            skipped += 1
            continue

        if beginning is None or ending is None:
            print(f"[跳過] {code} {year}：資產負債表資料不完整")
            skipped += 1
            continue

        annual_flows = {}

        for key, account in FLOW_ACCOUNTS.items():
            values = [
                get_value(
                    record.get("items", []),
                    account,
                    "quarterly_value",
                )
                for record in quarterly
            ]

            if any(value is None for value in values):
                annual_flows[key] = None
            else:
                annual_flows[key] = sum(values)

        beginning_items = beginning.get("items", [])
        ending_items = ending.get("items", [])

        averages = {}

        for key, account in BALANCE_ACCOUNTS.items():
            start_value = get_value(
                beginning_items,
                account,
                "value",
            )
            end_value = get_value(
                ending_items,
                account,
                "value",
            )

            averages[key] = average(
                start_value,
                end_value,
            )

        expected = {
            "roa_percent": calculate(
                annual_flows["net_income"],
                averages["assets"],
                True,
            ),
            "roe_percent": calculate(
                annual_flows["net_income"],
                averages["equity"],
                True,
            ),
            "inventory_turnover": calculate(
                annual_flows["cost"],
                averages["inventory"],
            ),
            "receivables_turnover": calculate(
                annual_flows["revenue"],
                averages["receivables"],
            ),
            "total_asset_turnover": calculate(
                annual_flows["revenue"],
                averages["assets"],
            ),
        }

        actual_metrics = annual_record.get("metrics", {})

        for metric_name, expected_value in expected.items():
            actual_value = actual_metrics.get(
                metric_name, {}
            ).get("value")

            if expected_value is None and actual_value is None:
                skipped += 1
                continue

            if expected_value is None or actual_value is None:
                failed += 1
                print(
                    f"[失敗] {code} {year} {metric_name}："
                    "一方有值、一方無值"
                )
                continue

            if abs(expected_value - actual_value) <= TOLERANCE:
                passed += 1
            else:
                failed += 1
                print(
                    f"[失敗] {code} {year} {metric_name}："
                    f"預期 {expected_value:.4f}，"
                    f"實際 {actual_value:.4f}"
                )

    print("\n========== 驗證結果 ==========")
    print(f"年度資料：{len(annual_records)}")
    print(f"Passed：{passed}")
    print(f"Failed：{failed}")
    print(f"Skipped：{skipped}")

    if failed == 0:
        print("\n所有可驗證的年度比率均符合公式。")
    else:
        print("\n發現計算差異，請檢查失敗項目。")


if __name__ == "__main__":
    main()
