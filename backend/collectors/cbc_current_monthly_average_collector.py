"""
Collect current CBC NTD/USD monthly average exchange-rate data.

Official dataset:
https://data.gov.tw/dataset/7232
CBC endpoint documented by the dataset:
https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_MonthYearly

This collector saves the raw response and prints its structure. It does not
use the obsolete BP01M01en PX dataset.
"""

import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUTPUT_FILE = OUTPUT_DIR / "cbc_usd_twd_monthly_average.json"

API_URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_MonthYearly"


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def preview(value, depth=0):
    pad = " " * depth
    if isinstance(value, dict):
        print(f"{pad}dict 欄位：{list(value.keys())[:25]}")
        for key, child in list(value.items())[:4]:
            if isinstance(child, (dict, list)):
                print(f"{pad}{key}:")
                preview(child, depth + 2)
            else:
                print(f"{pad}{key}: {str(child)[:300]}")
    elif isinstance(value, list):
        print(f"{pad}list 筆數：{len(value)}")
        for index, item in enumerate(value[:3]):
            print(f"{pad}[{index}]:")
            preview(item, depth + 2)
    else:
        print(f"{pad}{str(value)[:300]}")


def main():
    print("=" * 68)
    print("Company Analysis Agent - CBC Current Monthly Average Collector")
    print("=" * 68)
    print("資料項目：新臺幣兌美元銀行間市場收盤匯率（月平均）")
    print("資料來源：中央銀行／政府資料開放平臺 dataset 7232")
    print(f"API：{API_URL}")

    request = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "CompanyAnalysisAgent/1.0",
            "Accept": "application/json"
        }
    )
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=create_ssl_context())
    )

    try:
        with opener.open(request, timeout=45) as response:
            status_code = response.status
            raw_text = response.read().decode("utf-8-sig")
    except Exception as exc:
        print(f"\n下載失敗：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        print("\nAPI 回應不是 JSON，前 1200 字元如下：")
        print(raw_text[:1200])
        raise SystemExit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    saved = {
        "metadata": {
            "source": "Central Bank of the Republic of China (Taiwan)",
            "dataset_id": "data.gov.tw/7232",
            "dataset": "NTD/USD interbank closing rate - monthly average",
            "api_url": API_URL,
            "http_status": status_code,
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "license": "Open Government Data License, version 1.0"
        },
        "payload": payload
    }
    OUTPUT_FILE.write_text(
        json.dumps(saved, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\n下載成功")
    print(f"HTTP 狀態：{status_code}")
    print("API 回應結構：")
    preview(payload)
    print(f"\n原始資料已保存：{OUTPUT_FILE}")
    print("注意：尚未解析或計算年度平均值。")
    print("=" * 68)


if __name__ == "__main__":
    main()
