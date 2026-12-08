
import json
from pathlib import Path
from datetime import datetime


# 專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 原始資料與處理後資料的資料夾
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# 營收欄位
REVENUE_FIELDS = [
    "營業收入-當月營收",
    "營業收入-上月營收",
    "營業收入-去年當月營收",
    "累計營業收入-當月累計營收",
    "累計營業收入-去年累計營收",
]


def roc_month_to_ad(roc_month):
    """將民國年月轉換成西元年月，例如 11510 -> 2026-10。"""
    year = int(roc_month[:3]) + 1911
    month = int(roc_month[3:5])
    return f"{year}-{month:02d}"


def to_number(value):
    """將 API 回傳的數字字串轉成數值。"""
    if value is None or value == "":
        return None
    return float(value)


def process_revenue_data():
    """讀取最新營收資料，清理欄位並輸出處理後 JSON。"""

    files = sorted(RAW_DIR.glob("twse_monthly_revenue_*.json"))

    if not files:
        print("找不到原始營收資料，請先執行資料蒐集程式。")
        return

    latest_file = files[-1]

    with open(latest_file, "r", encoding="utf-8") as file:
        records = json.load(file)

    processed_records = []

    for record in records:
        processed = {
            "company_code": record["公司代號"],
            "company_name": record["公司名稱"],
            "industry": record["產業別"],
            "report_date": record["出表日期"],
            "period": roc_month_to_ad(record["資料年月"]),
            "monthly_revenue": to_number(record["營業收入-當月營收"]),
            "previous_month_revenue": to_number(record["營業收入-上月營收"]),
            "same_month_last_year_revenue": to_number(
                record["營業收入-去年當月營收"]
            ),
            "month_growth_percent": to_number(
                record["營業收入-上月比較增減(%)"]
            ),
            "year_growth_percent": to_number(
                record["營業收入-去年同月增減(%)"]
            ),
            "year_to_date_revenue": to_number(
                record["累計營業收入-當月累計營收"]
            ),
            "last_year_year_to_date_revenue": to_number(
                record["累計營業收入-去年累計營收"]
            ),
            "year_to_date_growth_percent": to_number(
                record["累計營業收入-前期比較增減(%)"]
            ),
            "note": record.get("備註", ""),
            "source": "TWSE OpenAPI",
            "status": "Verified",
        }

        processed_records.append(processed)

    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    output_file = PROCESSED_DIR / "monthly_revenue.json"

    with open(output_file, "w", encoding="utf-8") as file:
        json.dump(processed_records, file, ensure_ascii=False, indent=2)

    print(f"處理完成，共整理 {len(processed_records)} 筆資料。")
    print(f"輸出位置：{output_file}")


if __name__ == "__main__":
    process_revenue_data()
