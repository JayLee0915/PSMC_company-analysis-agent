
import json
from pathlib import Path

# 專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 年度財務績效資料
DATA_FILE = (
    PROJECT_ROOT
    / "data"
    / "processed"
    / "annual_financial_performance.json"
)


def main():
    print("========== 年度財務績效資料檢查 ==========")

    if not DATA_FILE.exists():
        print(f"找不到檔案：{DATA_FILE}")
        return

    with open(DATA_FILE, "r", encoding="utf-8") as file:
        data = json.load(file)

    print("資料型態：", type(data).__name__)

    if isinstance(data, dict):
        print("最外層欄位：", list(data.keys()))

        records = data.get("records", [])

        print("年度資料筆數：", len(records))

        if records:
            first = records[0]

            print("\n========== 第一筆年度資料 ==========")
            print("公司代號：", first.get("company_code"))
            print("公司名稱：", first.get("company_name"))
            print("年度：", first.get("year"))
            print("期間：", first.get("period"))

            print("\n========== 年度績效指標 ==========")

            for key, value in first.get("metrics", {}).items():
                print(f"{key}: {value}")

    elif isinstance(data, list):
        print("年度資料筆數：", len(data))

        if data:
            print("\n========== 第一筆年度資料 ==========")
            print(json.dumps(data[0], ensure_ascii=False, indent=2))

    else:
        print("無法辨識的資料格式。")


if __name__ == "__main__":
    main()
