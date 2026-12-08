"""
Collect CBC daily NTD/USD exchange-rate data for coverage inspection.

This is a diagnostic collector. It saves the raw response and reports
the actual date coverage; it does not assume that the dataset is current.
"""

import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUTPUT_FILE = OUTPUT_DIR / "cbc_usd_twd_daily.json"

ITEM_CODE = "BP01D01en"
API_URL = f"https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName={ITEM_CODE}"


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def main():
    print("=" * 64)
    print("Company Analysis Agent - CBC Daily Exchange Rate Collector")
    print("=" * 64)
    print(f"資料代碼：{ITEM_CODE}")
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
        with opener.open(request, timeout=60) as response:
            status_code = response.status
            raw_text = response.read().decode("utf-8-sig")
    except Exception as exc:
        print(f"\n下載失敗：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        print("\nAPI 回應不是有效 JSON。")
        print(raw_text[:1000])
        raise SystemExit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    saved = {
        "metadata": {
            "source": "Central Bank of the Republic of China (Taiwan)",
            "dataset": "NTD-USD Exchange Rates - Daily",
            "item_code": ITEM_CODE,
            "api_url": API_URL,
            "http_status": status_code,
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")
        },
        "payload": payload
    }
    OUTPUT_FILE.write_text(json.dumps(saved, ensure_ascii=False, indent=2), encoding="utf-8")

    meta = payload.get("meta", {})
    data = payload.get("data", {})
    rows = data.get("dataSets", [])
    labels = data.get("structure", {}).get("Table1", [])

    print("\n下載成功")
    print(f"HTTP 狀態：{status_code}")
    print(f"最後更新：{meta.get('last_updated')}")
    print(f"資料筆數：{len(rows) if isinstance(rows, list) else '非列表'}")
    print(f"結構欄位數：{len(labels) if isinstance(labels, list) else '未知'}")

    if isinstance(rows, list) and rows:
        print(f"第一筆資料：{rows[0]}")
        print(f"最後一筆資料：{rows[-1]}")
        try:
            dates = [str(row[0]) for row in rows if row and str(row[0]).isdigit()]
            print(f"最早日期：{min(dates) if dates else '無法判斷'}")
            print(f"最新日期：{max(dates) if dates else '無法判斷'}")
            recent = [row for row in rows if row and str(row[0]).startswith(("2021", "2022", "2023", "2024", "2025"))]
            print(f"2021–2025 資料筆數：{len(recent)}")
            if recent:
                print(f"2021–2025 第一筆：{recent[0]}")
                print(f"2021–2025 最後一筆：{recent[-1]}")
        except Exception as exc:
            print(f"日期範圍解析提示：{exc}")

    print(f"\n原始資料已保存：{OUTPUT_FILE}")
    print("這次只檢查資料涵蓋範圍，不進行分析。")
    print("=" * 64)


if __name__ == "__main__":
    main()
