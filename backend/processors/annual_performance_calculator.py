
import json
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "quarterly_income_statements.json"
)

OUTPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "annual_financial_performance.json"
)


def load_json(path):
    with open(path, "r", encoding="utf-8") as file:
        return json.load(file)


def save_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)

    with open(path, "w", encoding="utf-8") as file:
        json.dump(data, file, ensure_ascii=False, indent=2)


def get_account_value(items, account, field="quarterly_value"):
    """依照會計科目名稱取得數值。"""

    for item in items:
        if item.get("account") == account:
            return item.get(field)

    return None


def sum_quarterly_values(records, account):
    """加總四季單季金額。"""

    values = []

    for record in records:
        value = get_account_value(record.get("items", []), account)

        if value is None:
            return None

        values.append(float(value))

    if len(values) != 4:
        return None

    return sum(values)


def calculate_margin(profit, revenue):
    """計算獲利率。"""

    if profit is None or revenue is None or revenue == 0:
        return None

    return round(profit / revenue * 100, 4)


def create_metric(value, unit):
    if value is None:
        return {
            "value": None,
            "unit": unit,
            "status": "Unavailable"
        }

    return {
        "value": round(value, 4),
        "unit": unit,
        "status": "Calculated"
    }


def main():
    data = load_json(INPUT_FILE)
    records = data.get("records", [])

    grouped = defaultdict(list)

    # 依照公司與年度分組
    for record in records:
        key = (
            record.get("company_code"),
            record.get("year")
        )

        grouped[key].append(record)

    results = []

    for (company_code, year), quarters in sorted(grouped.items()):
        quarters.sort(key=lambda item: item.get("quarter", 0))

        # 確認是否有完整四季資料
        if len(quarters) != 4:
            print(
                f"資料不完整：{company_code} {year}，"
                f"只有 {len(quarters)} 季"
            )
            continue

        revenue = sum_quarterly_values(
            quarters, "營業收入合計"
        )

        gross_profit = sum_quarterly_values(
            quarters, "營業毛利（毛損）淨額"
        )

        operating_income = sum_quarterly_values(
            quarters, "營業利益（損失）"
        )

        net_income = sum_quarterly_values(
            quarters, "本期淨利（淨損）"
        )

        # EPS 使用第四季財報的年度累計數字
        q4_items = quarters[-1].get("items", [])

        annual_eps = get_account_value(
            q4_items,
            "基本每股盈餘",
            field="cumulative_value"
        )

        # 計算獲利率
        gross_margin = calculate_margin(
            gross_profit, revenue
        )

        operating_margin = calculate_margin(
            operating_income, revenue
        )

        net_margin = calculate_margin(
            net_income, revenue
        )

        result = {
            "company_code": company_code,
            "company_name": quarters[0].get("company_name"),
            "year": year,
            "period": str(year),
            "annual": True,
            "source": "MOPS Financial Comparison Portal",
            "status": "Calculated",
            "currency_unit": "新台幣仟元",
            "eps_unit": "元",
            "metrics": {
                "revenue": create_metric(
                    revenue, "新台幣仟元"
                ),
                "gross_profit": create_metric(
                    gross_profit, "新台幣仟元"
                ),
                "operating_income": create_metric(
                    operating_income, "新台幣仟元"
                ),
                "net_income": create_metric(
                    net_income, "新台幣仟元"
                ),
                "basic_eps": create_metric(
                    annual_eps, "元"
                ),
                "gross_margin_percent": create_metric(
                    gross_margin, "%"
                ),
                "operating_margin_percent": create_metric(
                    operating_margin, "%"
                ),
                "net_margin_percent": create_metric(
                    net_margin, "%"
                )
            }
        }

        results.append(result)

    calculated_count = 0
    unavailable_count = 0

    for record in results:
        for metric in record["metrics"].values():
            if metric["status"] == "Calculated":
                calculated_count += 1
            else:
                unavailable_count += 1

    output = {
        "description": "三家公司年度財務績效分析",
        "calculation_basis": {
            "income": "四季單季損益表數值加總",
            "eps": "使用第四季財報的年度累計基本每股盈餘",
            "margin": "年度獲利項目除以年度營業收入"
        },
        "record_count": len(results),
        "calculated_metrics": calculated_count,
        "unavailable_metrics": unavailable_count,
        "records": results
    }

    save_json(OUTPUT_FILE, output)

    print("========== 年度財務績效計算完成 ==========")
    print(f"年度資料：{len(results)}")
    print(f"已計算指標：{calculated_count}")
    print(f"無法取得指標：{unavailable_count}")
    print(f"\n輸出位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
