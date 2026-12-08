
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

INPUT_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "financial_ratios.json"
)

RATIO_NAMES = {
    "gross_margin_percent": "毛利率",
    "operating_margin_percent": "營業利益率",
    "net_profit_margin_percent": "淨利率",
    "current_ratio": "流動比率",
    "quick_ratio": "速動比率",
    "debt_ratio_percent": "負債比率",
}

COMPANIES = {
    "2357": "華碩 ASUS",
    "2376": "技嘉 GIGABYTE",
    "2377": "微星 MSI",
}

def main():
    records = json.loads(
        INPUT_FILE.read_text(encoding="utf-8")
    )

    print("========== 2025Q4 財務比率 ==========")

    for company_code, company_name in COMPANIES.items():
        record = next(
            (
                item for item in records
                if item["company_code"] == company_code
                and item["period"] == "2025Q4"
            ),
            None,
        )

        print(f"\n===== {company_name} =====")

        if record is None:
            print("找不到資料")
            continue

        for key, label in RATIO_NAMES.items():
            value = record["ratios"].get(key)

            if value is None:
                print(f"{label}：Unavailable")
            elif key.endswith("_percent"):
                print(f"{label}：{value}%")
            else:
                print(f"{label}：{value} 倍")

if __name__ == "__main__":
    main()