
import json
from pathlib import Path
from collections import defaultdict

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "advanced_financial_ratios.json"
)

COMPANIES = {
    "2357": "華碩 ASUS",
    "2376": "技嘉 GIGABYTE",
    "2377": "微星 MSI",
}

METRICS = {
    "roa_percent": "ROA",
    "roe_percent": "ROE",
    "inventory_turnover": "存貨週轉率",
    "receivables_turnover": "應收帳款週轉率",
    "total_asset_turnover": "總資產週轉率",
}


def load_data():
    with INPUT_FILE.open("r", encoding="utf-8") as file:
        return json.load(file)


def main():
    data = load_data()
    records = data["records"]

    grouped = defaultdict(list)

    for record in records:
        key = (
            str(record["company_code"]),
            int(record["year"]),
        )
        grouped[key].append(record)

    print("\n========== 2021–2025 五年財務比率趨勢 ==========")

    for code, company_name in COMPANIES.items():
        print(f"\n{'=' * 12} {company_name} {'=' * 12}")

        for year in range(2021, 2026):
            yearly_records = sorted(
                grouped.get((code, year), []),
                key=lambda item: item["quarter"],
            )

            print(f"\n--- {year} 年 ---")

            if not yearly_records:
                print("沒有資料")
                continue

            for metric_key, metric_name in METRICS.items():
                values = []

                for record in yearly_records:
                    metric = record["metrics"][metric_key]
                    value = metric.get("value")

                    if value is not None:
                        values.append(value)

                if not values:
                    print(f"{metric_name}：無可用資料")
                    continue

                average = sum(values) / len(values)

                q4_record = next(
                    (
                        item for item in yearly_records
                        if item["quarter"] == 4
                    ),
                    None,
                )

                q4_value = None

                if q4_record:
                    q4_value = q4_record["metrics"][
                        metric_key
                    ].get("value")

                if metric_key.endswith("_percent"):
                    average_text = f"{average:.2f}%"
                    q4_text = (
                        f"{q4_value:.2f}%"
                        if q4_value is not None
                        else "無資料"
                    )
                else:
                    average_text = f"{average:.2f} 次"
                    q4_text = (
                        f"{q4_value:.2f} 次"
                        if q4_value is not None
                        else "無資料"
                    )

                print(
                    f"{metric_name}："
                    f"季度年化值平均 {average_text}｜"
                    f"Q4 {q4_text}"
                )

    print("\n========== 趨勢整理完成 ==========")
    print("注意：季度年化值的年度平均不等於全年實際財務比率。")


if __name__ == "__main__":
    main()
