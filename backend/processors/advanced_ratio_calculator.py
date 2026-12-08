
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

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "advanced_financial_ratios.json"
)


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_income_records(data):
    if isinstance(data, dict):
        return data.get("records", [])
    return data


def get_account_value(items, account, value_field):
    for item in items:
        if item.get("account") == account:
            value = item.get(value_field)

            if value is None:
                return None

            try:
                return float(value)
            except (ValueError, TypeError):
                return None

    return None


def previous_period(year, quarter):
    if quarter == 1:
        return year - 1, 4

    return year, quarter - 1


def average_value(previous, current):
    if previous is None or current is None:
        return None

    return (previous + current) / 2


def calculate_ratio(numerator, denominator, multiplier=1):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    return numerator * multiplier / denominator


def build_balance_map(records):
    result = {}

    for record in records:
        key = (
            str(record["company_code"]),
            int(record["year"]),
            int(record["quarter"]),
        )

        result[key] = record

    return result


def main():
    income_data = load_json(INCOME_FILE)
    balance_data = load_json(BALANCE_FILE)

    income_records = get_income_records(income_data)

    if not isinstance(balance_data, list):
        raise ValueError(
            "balance_sheets.json 格式不是原本的清單格式，請先檢查檔案"
        )

    balance_map = build_balance_map(balance_data)

    results = []

    success_count = 0
    unavailable_count = 0

    for income_record in income_records:
        company_code = str(
            income_record["company_code"]
        )

        year = int(income_record["year"])
        quarter = int(income_record["quarter"])

        current_key = (
            company_code,
            year,
            quarter,
        )

        prev_year, prev_quarter = previous_period(
            year,
            quarter,
        )

        previous_key = (
            company_code,
            prev_year,
            prev_quarter,
        )

        current_balance = balance_map.get(current_key)
        previous_balance = balance_map.get(previous_key)

        income_items = income_record.get("items", [])

        current_items = (
            current_balance.get("items", [])
            if current_balance else []
        )

        previous_items = (
            previous_balance.get("items", [])
            if previous_balance else []
        )

        # 單季損益表資料
        net_income = get_account_value(
            income_items,
            "本期淨利（淨損）",
            "quarterly_value",
        )

        revenue = get_account_value(
            income_items,
            "營業收入合計",
            "quarterly_value",
        )

        operating_cost = get_account_value(
            income_items,
            "營業成本合計",
            "quarterly_value",
        )

        # 期末資產負債表資料
        current_assets = {
            "total_assets": get_account_value(
                current_items,
                "資產總額",
                "value",
            ),
            "equity": get_account_value(
                current_items,
                "權益總額",
                "value",
            ),
            "inventory": get_account_value(
                current_items,
                "存貨",
                "value",
            ),
            "receivables": get_account_value(
                current_items,
                "應收帳款淨額",
                "value",
            ),
        }

        previous_assets = {
            "total_assets": get_account_value(
                previous_items,
                "資產總額",
                "value",
            ),
            "equity": get_account_value(
                previous_items,
                "權益總額",
                "value",
            ),
            "inventory": get_account_value(
                previous_items,
                "存貨",
                "value",
            ),
            "receivables": get_account_value(
                previous_items,
                "應收帳款淨額",
                "value",
            ),
        }

        # 計算平均餘額
        average_assets = average_value(
            previous_assets["total_assets"],
            current_assets["total_assets"],
        )

        average_equity = average_value(
            previous_assets["equity"],
            current_assets["equity"],
        )

        average_inventory = average_value(
            previous_assets["inventory"],
            current_assets["inventory"],
        )

        average_receivables = average_value(
            previous_assets["receivables"],
            current_assets["receivables"],
        )

        # 計算五項進階財務比率
        ratios = {
            "roa_percent": calculate_ratio(
                net_income,
                average_assets,
                400,
            ),
            "roe_percent": calculate_ratio(
                net_income,
                average_equity,
                400,
            ),
            "inventory_turnover": calculate_ratio(
                operating_cost,
                average_inventory,
                4,
            ),
            "receivables_turnover": calculate_ratio(
                revenue,
                average_receivables,
                4,
            ),
            "total_asset_turnover": calculate_ratio(
                revenue,
                average_assets,
                4,
            ),
        }

        metrics = {}

        for name, value in ratios.items():
            if value is None:
                metrics[name] = {
                    "value": None,
                    "status": "Unavailable",
                }
                unavailable_count += 1
            else:
                metrics[name] = {
                    "value": round(value, 4),
                    "status": "Calculated",
                }
                success_count += 1

        results.append({
            "company_code": company_code,
            "company_name": income_record.get(
                "company_name",
                "",
            ),
            "year": year,
            "quarter": quarter,
            "period": f"{year}Q{quarter}",
            "annualized": True,
            "source": "MOPS",
            "metrics": metrics,
        })

    output = {
        "description": "進階財務比率，單季流量年化",
        "record_count": len(results),
        "calculated_metrics": success_count,
        "unavailable_metrics": unavailable_count,
        "records": results,
    }

    OUTPUT_FILE.parent.mkdir(
        parents=True,
        exist_ok=True,
    )

    OUTPUT_FILE.write_text(
        json.dumps(
            output,
            ensure_ascii=False,
            indent=2,
        ),
        encoding="utf-8",
    )

    print("\n========== 進階財務比率計算結果 ==========")
    print(f"成功配對並處理季度：{len(results)}")
    print(f"成功計算指標：{success_count}")
    print(f"無法計算指標：{unavailable_count}")

    print("\n各公司資料筆數：")

    for code in ["2357", "2376", "2377"]:
        count = sum(
            1 for record in results
            if record["company_code"] == code
        )
        print(f"{code}：{count} 筆")

    print(f"\n輸出檔案：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
