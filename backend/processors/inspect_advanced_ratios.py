
import json
from pathlib import Path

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
    "roa_percent": "ROA 資產報酬率",
    "roe_percent": "ROE 股東權益報酬率",
    "inventory_turnover": "存貨週轉率",
    "receivables_turnover": "應收帳款週轉率",
    "total_asset_turnover": "總資產週轉率",
}

def main():
    with INPUT_FILE.open(
        "r",
        encoding="utf-8",
    ) as file:
        data = json.load(file)

    records = data["records"]

    print("\n========== 2025Q4 進階財務比率 ==========")

    for code, company_name in COMPANIES.items():
        record = next(
            (
                item for item in records
                if item["company_code"] == code
                and item["period"] == "2025Q4"
            ),
            None,
        )

        print(f"\n===== {company_name} =====")

        if record is None:
            print("找不到資料")
            continue

        for key, label in METRICS.items():
            metric = record["metrics"][key]
            value = metric["value"]

            if value is None:
                print(f"{label}：Unavailable")
            elif key.endswith("_percent"):
                print(f"{label}：{value:.2f}%")
            else:
                print(f"{label}：{value:.2f} 次")

    print("\n========== 檢查完成 ==========")

if __name__ == "__main__":
    main()