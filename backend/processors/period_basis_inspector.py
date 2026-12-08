
import json
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "income_statements.json"
)

TARGET_COMPANY = "2377"  # 微星


def get_value(items, account_name):
    """取得指定財務科目的數值。"""

    for item in items:
        if item["account"].strip() == account_name:
            return item["value"]

    return None


def format_value(value):
    if value is None:
        return "缺少"
    return f"{value:,.2f}" if isinstance(value, float) else f"{value:,}"


def main():
    if not INPUT_FILE.exists():
        print("找不到 income_statements.json")
        return

    with INPUT_FILE.open("r", encoding="utf-8") as file:
        data = json.load(file)

    records = [
        record
        for record in data["records"]
        if record["company_code"] == TARGET_COMPANY
    ]

    records.sort(key=lambda x: (x["year"], x["quarter"]))

    print("公司：微星（2377）")
    print("以下金額單位為新台幣仟元，EPS 單位為元")
    print("=" * 95)

    previous = {}

    for record in records:
        year = record["year"]
        quarter = record["quarter"]
        period = record["period"]
        items = record["items"]

        revenue = get_value(items, "營業收入合計")
        operating_income = get_value(items, "營業利益（損失）")
        net_income = get_value(items, "本期淨利（淨損）")
        eps = get_value(items, "基本每股盈餘")

        print(f"\n{period}")
        print(f"  營業收入：{format_value(revenue)}")
        print(f"  營業利益：{format_value(operating_income)}")
        print(f"  本期淨利：{format_value(net_income)}")
        print(f"  基本 EPS：{format_value(eps)}")

        # 與上一季比較，僅作為口徑觀察線索
        if year == previous.get("year") and previous.get("quarter") == quarter - 1:
            print("  與上一季原始數字比較：")

            for label, current, old in [
                ("營收差額", revenue, previous.get("revenue")),
                ("營業利益差額", operating_income, previous.get("operating_income")),
                ("本期淨利差額", net_income, previous.get("net_income")),
                ("EPS 差額", eps, previous.get("eps")),
            ]:
                if current is not None and old is not None:
                    print(f"    {label}：{format_value(current - old)}")

        previous = {
            "year": year,
            "quarter": quarter,
            "revenue": revenue,
            "operating_income": operating_income,
            "net_income": net_income,
            "eps": eps,
        }

    print("\n" + "=" * 95)
    print("檢查完成。以上只呈現原始數字與季間差額，尚未修改任何資料。")


if __name__ == "__main__":
    main()
