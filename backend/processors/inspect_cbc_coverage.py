"""
Inspect CBC annual exchange-rate coverage and metadata.
Read-only: does not modify the downloaded source JSON.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = ROOT / "data" / "raw" / "pestel" / "economic" / "cbc_usd_twd_annual.json"


def main():
    print("=" * 68)
    print("Company Analysis Agent - CBC Coverage Inspector")
    print("=" * 68)

    if not SOURCE_FILE.exists():
        print(f"找不到資料檔：{SOURCE_FILE}")
        raise SystemExit(1)

    with SOURCE_FILE.open("r", encoding="utf-8") as file:
        saved = json.load(file)

    payload = saved.get("payload", {})
    meta = payload.get("meta", {})
    data = payload.get("data", {})
    datasets = data.get("dataSets", [])
    structure = data.get("structure", {})

    print("\n[1] 資料集說明")
    for key in ("title", "sender", "prepared", "filename", "note", "refperiod", "last_updated", "units"):
        print(f"{key}: {meta.get(key, '(欄位不存在)')}")

    print("\n[2] 欄位對照")
    table = structure.get("Table1", [])
    labels = [item.get("data", str(item)) if isinstance(item, dict) else str(item) for item in table]
    for index, label in enumerate(labels, start=1):
        print(f"第 {index + 1} 欄（dataSets index {index}）：{label}")

    print("\n[3] 年度資料範圍")
    print(f"資料筆數：{len(datasets)}")

    if datasets:
        print(f"第一筆：{datasets[0]}")
        print(f"最後一筆：{datasets[-1]}")

        years = []
        for row in datasets:
            try:
                years.append(int(str(row[0]).strip()))
            except (ValueError, TypeError, IndexError):
                pass

        if years:
            print(f"最早年份：{min(years)}")
            print(f"最新年份：{max(years)}")
            print("\n[4] 2021–2025 年資料")
            target_rows = [row for row in datasets if str(row[0]).strip() in {"2021", "2022", "2023", "2024", "2025"}]
            if target_rows:
                for row in target_rows:
                    print(row)
            else:
                print("目前 API 回傳資料中沒有 2021–2025 年。")
        else:
            print("無法從第一欄辨識年份。")

    print("\n檢查完成：原始 JSON 未被修改。")
    print("=" * 68)


if __name__ == "__main__":
    main()
