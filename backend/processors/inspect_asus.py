
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

FILE = ROOT / "data" / "processed" / "quarterly_income_statements.json"

with open(FILE, "r", encoding="utf-8") as f:
    data = json.load(f)

target_periods = ["2022Q1", "2022Q2"]

for record in data["records"]:
    if record["company_code"] != "2357":
        continue

    if record["period"] not in target_periods:
        continue

    print("\n" + "=" * 60)
    print(f"華碩 {record['period']}")
    print("=" * 60)

    for item in record["items"]:
        account = item.get("account", "")

        if any(word in account for word in ["毛利", "費用", "利益", "損益"]):
            print(
                f"{account}\n"
                f"  單位：{item.get('unit')}\n"
                f"  累計數值：{item.get('cumulative_value')}\n"
                f"  單季數值：{item.get('quarterly_value')}\n"
                f"  狀態：{item.get('conversion_status')}"
            )
