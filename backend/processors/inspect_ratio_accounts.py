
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

KEYWORDS = [
    "營業收入",
    "營業成本",
    "營業毛利",
    "營業費用",
    "營業利益",
    "本期淨利",
    "繼續營業",
    "每股盈餘",
    "流動資產",
    "現金",
    "存貨",
    "應收帳款",
    "流動負債",
    "資產總額",
    "負債總額",
    "權益總額",
]


def load_records(file_path):
    """讀取不同結構的 JSON，統一取得財報 records。"""

    data = json.loads(file_path.read_text(encoding="utf-8"))

    if isinstance(data, dict):
        records = data.get("records", [])
    elif isinstance(data, list):
        records = data
    else:
        raise ValueError("不支援的 JSON 結構")

    if not isinstance(records, list):
        raise ValueError("records 不是清單")

    return records


def inspect_file(file_path, dataset_name, value_field):
    print(f"\n========== {dataset_name} ==========")

    if not file_path.exists():
        print(f"找不到檔案：{file_path}")
        return

    records = load_records(file_path)

    account_stats = defaultdict(lambda: {
        "count": 0,
        "companies": set(),
        "units": set(),
        "missing_values": 0,
    })

    for record in records:
        company_code = record.get("company_code", "未知")

        for item in record.get("items", []):
            account = item.get("account", "")

            if not any(keyword in account for keyword in KEYWORDS):
                continue

            info = account_stats[account]

            info["count"] += 1
            info["companies"].add(company_code)

            if item.get("unit"):
                info["units"].add(item["unit"])

            if item.get(value_field) is None:
                info["missing_values"] += 1

    print(f"財報數量：{len(records)}")
    print(f"符合關鍵字的科目數：{len(account_stats)}\n")

    for account in sorted(account_stats):
        info = account_stats[account]

        companies = ", ".join(sorted(info["companies"]))
        units = ", ".join(sorted(info["units"]))

        print(f"科目：{account}")
        print(f"  出現次數：{info['count']}")
        print(f"  公司：{companies}")
        print(f"  單位：{units}")
        print(f"  缺少數值：{info['missing_values']}")


def main():
    inspect_file(
        INCOME_FILE,
        "季度損益表",
        "quarterly_value",
    )

    inspect_file(
        BALANCE_FILE,
        "資產負債表",
        "value",
    )


if __name__ == "__main__":
    main()
