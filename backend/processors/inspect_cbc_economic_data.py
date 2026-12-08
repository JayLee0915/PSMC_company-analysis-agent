"""
Inspect the saved CBC annual exchange-rate JSON structure.
This is a read-only diagnostic utility; it does not modify source data.
"""

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
SOURCE_FILE = ROOT / "data" / "raw" / "pestel" / "economic" / "cbc_usd_twd_annual.json"


def describe(value, indent=0, max_items=5):
    prefix = " " * indent
    if isinstance(value, dict):
        print(f"{prefix}dict ({len(value)} keys)")
        for index, (key, child) in enumerate(value.items()):
            if index >= max_items:
                print(f"{prefix}  ... 其餘 {len(value) - max_items} 個欄位省略")
                break
            if isinstance(child, (dict, list)):
                print(f"{prefix}  {key}:")
                describe(child, indent + 4, max_items)
            else:
                print(f"{prefix}  {key}: {repr(child)[:250]}")
    elif isinstance(value, list):
        print(f"{prefix}list ({len(value)} items)")
        for index, child in enumerate(value[:max_items]):
            print(f"{prefix}  [{index}]:")
            describe(child, indent + 4, max_items)
        if len(value) > max_items:
            print(f"{prefix}  ... 其餘 {len(value) - max_items} 筆省略")
    else:
        print(f"{prefix}{repr(value)[:250]}")


def main():
    print("=" * 68)
    print("Company Analysis Agent - CBC JSON Structure Inspector")
    print("=" * 68)

    if not SOURCE_FILE.exists():
        print(f"找不到資料檔：{SOURCE_FILE}")
        print("請先成功執行 cbc_economic_collector.py。")
        raise SystemExit(1)

    with SOURCE_FILE.open("r", encoding="utf-8") as file:
        saved = json.load(file)

    payload = saved.get("payload", {})
    print("\n[1] Metadata")
    describe(saved.get("metadata", {}), indent=2)

    print("\n[2] API meta")
    describe(payload.get("meta", {}), indent=2)

    data = payload.get("data", {})
    print("\n[3] dataSets")
    describe(data.get("dataSets", {}), indent=2, max_items=3)

    print("\n[4] structure")
    describe(data.get("structure", {}), indent=2, max_items=8)

    print("\n" + "=" * 68)
    print("檢查完成。這支程式只讀取資料，不會修改或覆蓋 JSON。")
    print("=" * 68)


if __name__ == "__main__":
    main()
