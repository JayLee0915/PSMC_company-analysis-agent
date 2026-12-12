
import json
from pathlib import Path
from collections import defaultdict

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
    / "annual_financial_ratios.json"
)

COMPANIES = {
    "2357": "華碩",
    "2376": "技嘉",
    "2377": "微星",
}

YEARS = range(2021, 2026)

# 金額單位為新台幣仟元，允許 1 仟元的誤差
VALIDATION_TOLERANCE = 1.0

FLOW_ACCOUNTS = [
    "營業收入合計",
    "營業成本合計",
    "本期淨利（淨損）",
]

# 各項財務比率的單位
METRIC_UNITS = {
    "roa_percent": "%",
    "roe_percent": "%",
    "inventory_turnover": "次",
    "receivables_turnover": "次",
    "total_asset_turnover": "次",
}


def load_json(path):
    with path.open("r", encoding="utf-8") as file:
        return json.load(file)


def get_records(data):
    if isinstance(data, dict):
        return data.get("records", [])
    return data


def get_account_item(items, account):
    for item in items:
        if item.get("account") == account:
            return item
    return None


def get_account_value(items, account, field):
    item = get_account_item(items, account)

    if item is None:
        return None

    value = item.get(field)

    if value is None:
        return None

    try:
        return float(value)
    except (ValueError, TypeError):
        return None


def average_value(beginning, ending):
    if beginning is None or ending is None:
        return None

    return (beginning + ending) / 2


def calculate_ratio(numerator, denominator, percentage=False):
    if numerator is None or denominator is None:
        return None

    if denominator == 0:
        return None

    result = numerator / denominator

    if percentage:
        result *= 100

    return round(result, 4)


def validate_annual_income(quarterly_records):
    """
    驗證四季單季損益加總是否等於 Q4 年度累計數字。
    """

    annual_values = {}

    for account in FLOW_ACCOUNTS:
        quarterly_sum = 0
        complete = True

        for quarter in range(1, 5):
            record = quarterly_records[quarter]
            items = record.get("items", [])

            item = get_account_item(items, account)

            if item is None:
                print(f"    [錯誤] 缺少科目：{account}")
                complete = False
                break

            if item.get("conversion_status") != "Converted":
                print(
                    f"    [錯誤] {account} "
                    f"Q{quarter} 尚未成功轉換"
                )
                complete = False
                break

            value = get_account_value(
                items,
                account,
                "quarterly_value",
            )

            if value is None:
                print(
                    f"    [錯誤] {account} "
                    f"Q{quarter} 缺少單季數值"
                )
                complete = False
                break

            quarterly_sum += value

        if not complete:
            return None

        # Q4 的年度累計數字作為驗證基準
        q4_items = quarterly_records[4].get("items", [])

        q4_cumulative = get_account_value(
            q4_items,
            account,
            "cumulative_value",
        )

        if q4_cumulative is None:
            print(
                f"    [錯誤] {account} "
                "缺少 Q4 年度累計數字"
            )
            return None

        difference = abs(quarterly_sum - q4_cumulative)

        print(
            f"    {account}："
            f"四季加總={quarterly_sum:,.0f}，"
            f"Q4 累計={q4_cumulative:,.0f}，"
            f"差異={difference:,.0f}"
        )

        if difference > VALIDATION_TOLERANCE:
            print(
                f"    [驗證失敗] {account} "
                "四季加總與全年累計不一致"
            )
            return None

        annual_values[account] = quarterly_sum

    return annual_values


def main():
    income_data = load_json(INCOME_FILE)
    balance_data = load_json(BALANCE_FILE)

    income_records = get_records(income_data)
    balance_records = get_records(balance_data)

    # 依公司及年度整理四季損益表
    income_map = defaultdict(dict)

    for record in income_records:
        code = str(record["company_code"])
        year = int(record["year"])
        quarter = int(record["quarter"])

        income_map[(code, year)][quarter] = record

    # 依公司、年度、季度整理資產負債表
    balance_map = {}

    for record in balance_records:
        key = (
            str(record["company_code"]),
            int(record["year"]),
            int(record["quarter"]),
        )

        balance_map[key] = record

    results = []
    calculated_count = 0
    unavailable_count = 0

    validation_passed = 0
    validation_failed = 0

    for code, company_name in COMPANIES.items():

        for year in YEARS:
            print(f"\n========== {company_name} {year} ==========")

            quarterly_records = income_map.get(
                (code, year),
                {},
            )

            # 必須有完整四季資料
            if set(quarterly_records.keys()) != {1, 2, 3, 4}:
                print(
                    f"[略過] {company_name} {year}："
                    "缺少完整四季損益表"
                )
                validation_failed += 1
                continue

            # 驗證四季加總與 Q4 年度累計數字
            annual_values = validate_annual_income(
                quarterly_records
            )

            if annual_values is None:
                print(
                    f"[略過] {company_name} {year}："
                    "損益表年度交叉驗證失敗"
                )
                validation_failed += 1
                continue

            validation_passed += 1

            annual_revenue = annual_values["營業收入合計"]
            annual_cost = annual_values["營業成本合計"]
            annual_net_income = annual_values["本期淨利（淨損）"]

            # 年初：前一年 Q4
            beginning_balance = balance_map.get(
                (code, year - 1, 4)
            )

            # 年末：當年 Q4
            ending_balance = balance_map.get(
                (code, year, 4)
            )

            if beginning_balance is None or ending_balance is None:
                print(
                    f"[略過] {company_name} {year}："
                    "缺少年初或年末資產負債表"
                )
                continue

            beginning_items = beginning_balance.get(
                "items", []
            )

            ending_items = ending_balance.get(
                "items", []
            )

            balance_accounts = [
                "資產總額",
                "權益總額",
                "存貨",
                "應收帳款淨額",
            ]

            averages = {}

            balance_complete = True

            for account in balance_accounts:
                beginning = get_account_value(
                    beginning_items,
                    account,
                    "value",
                )

                ending = get_account_value(
                    ending_items,
                    account,
                    "value",
                )

                averages[account] = average_value(
                    beginning,
                    ending,
                )

                if averages[account] is None:
                    print(
                        f"    [錯誤] 缺少資產負債表科目："
                        f"{account}"
                    )
                    balance_complete = False

            if not balance_complete:
                print(
                    f"[略過] {company_name} {year}："
                    "資產負債表資料不完整"
                )
                continue

            # 年度財務比率
            metrics = {
                "roa_percent": calculate_ratio(
                    annual_net_income,
                    averages["資產總額"],
                    percentage=True,
                ),

                "roe_percent": calculate_ratio(
                    annual_net_income,
                    averages["權益總額"],
                    percentage=True,
                ),

                "inventory_turnover": calculate_ratio(
                    annual_cost,
                    averages["存貨"],
                ),

                "receivables_turnover": calculate_ratio(
                    annual_revenue,
                    averages["應收帳款淨額"],
                ),

                "total_asset_turnover": calculate_ratio(
                    annual_revenue,
                    averages["資產總額"],
                ),
            }

            formatted_metrics = {}

            for name, value in metrics.items():
                if value is None:
                    formatted_metrics[name] = {
                        "value": None,
                        "unit": METRIC_UNITS[name],
                        "status": "Unavailable",
                    }
                    unavailable_count += 1
                else:
                    formatted_metrics[name] = {
                        "value": value,
                        "unit": METRIC_UNITS[name],
                        "status": "Calculated",
                    }
                    calculated_count += 1

            results.append({
                "company_code": code,
                "company_name": company_name,
                "year": year,
                "period": str(year),
                "annual": True,
                "income_basis": "四季單季損益加總",
                "balance_basis": "年初與年末餘額平均",
                "income_validation": "Passed",
                "metrics": formatted_metrics,
            })

            print(f"[完成] {company_name} {year}")

    output = {
        "description": "年度財務比率",
        "calculation_basis": {
            "income": "四季單季損益加總，並與 Q4 年度累計數字交叉驗證",
            "average_balance": "年初與年末資產負債表餘額平均",
            "roa": "全年淨利 / 平均總資產",
            "roe": "全年淨利 / 平均權益",
            "inventory_turnover": "全年營業成本 / 平均存貨",
            "receivables_turnover": "全年營收 / 平均應收帳款",
            "total_asset_turnover": "全年營收 / 平均總資產",
        },
        "validation_summary": {
            "passed": validation_passed,
            "failed": validation_failed,
            "tolerance": VALIDATION_TOLERANCE,
        },
        "record_count": len(results),
        "calculated_metrics": calculated_count,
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

    print("\n========== 年度財務比率計算結果 ==========")
    print(f"年度資料：{len(results)}")
    print(f"交叉驗證成功：{validation_passed}")
    print(f"交叉驗證失敗：{validation_failed}")
    print(f"成功計算指標：{calculated_count}")
    print(f"無法計算指標：{unavailable_count}")
    print(f"輸出檔案：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
