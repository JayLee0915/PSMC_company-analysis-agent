
import json
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]

FILES = [
    PROJECT_ROOT / "data" / "processed" / "quarterly_income_statements.json",
    PROJECT_ROOT / "data" / "processed" / "balance_sheets.json",
]

for file_path in FILES:
    print(f"\n========== {file_path.name} ==========")

    data = json.loads(file_path.read_text(encoding="utf-8"))

    print("最外層資料型態：", type(data).__name__)

    if isinstance(data, dict):
        print("最外層 keys：", list(data.keys()))

        for key, value in data.items():
            print(f"\nKey：{key}")
            print("Value 型態：", type(value).__name__)

            if isinstance(value, list):
                print("清單長度：", len(value))
                if value:
                    print("第一筆資料：", value[0])

            elif isinstance(value, dict):
                print("內層 keys：", list(value.keys())[:15])

            else:
                print("Value：", value)

    elif isinstance(data, list):
        print("清單長度：", len(data))
        if data:
            print("第一筆資料：", data[0])
