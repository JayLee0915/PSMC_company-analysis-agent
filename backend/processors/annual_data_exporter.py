
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"
OUTPUT_FILE = PROJECT_ROOT / "frontend" / "public" / "data" / "annual_financial_data.json"

PERFORMANCE_FILE = PROCESSED_DIR / "annual_financial_performance.json"
RATIOS_FILE = PROCESSED_DIR / "annual_financial_ratios.json"


def load_records(file_path):
    with open(file_path, "r", encoding="utf-8") as file:
        data = json.load(file)

    if isinstance(data, dict):
        return data.get("records", [])

    if isinstance(data, list):
        return data

    raise ValueError(f"不支援的資料格式：{file_path}")


def main():
    performance_records = load_records(PERFORMANCE_FILE)
    ratio_records = load_records(RATIOS_FILE)

    ratio_lookup = {
        (record["company_code"], record["year"]): record
        for record in ratio_records
    }

    merged_records = []

    for performance in performance_records:
        key = (
            performance["company_code"],
            performance["year"]
        )

        ratio = ratio_lookup.get(key)

        if ratio is None:
            raise ValueError(f"找不到對應年度比率：{key}")

        merged_records.append({
            "company_code": performance["company_code"],
            "company_name": performance["company_name"],
            "year": performance["year"],
            "performance": performance["metrics"],
            "ratios": ratio["metrics"],
            "income_basis": ratio.get("income_basis"),
            "balance_basis": ratio.get("balance_basis")
        })

    merged_records.sort(
        key=lambda item: (
            item["company_code"],
            item["year"]
        )
    )

    output = {
        "description": "Annual financial performance and ratios",
        "period": "2021-2025",
        "company_count": 3,
        "record_count": len(merged_records),
        "companies": ["2357", "2376", "2377"],
        "records": merged_records
    }

    OUTPUT_FILE.parent.mkdir(parents=True, exist_ok=True)

    with open(OUTPUT_FILE, "w", encoding="utf-8") as file:
        json.dump(output, file, ensure_ascii=False, indent=2)

    print("========== 年度財務資料整合 ==========")
    print(f"績效資料：{len(performance_records)} 筆")
    print(f"比率資料：{len(ratio_records)} 筆")
    print(f"整合資料：{len(merged_records)} 筆")
    print(f"輸出位置：{OUTPUT_FILE}")


if __name__ == "__main__":
    main()
