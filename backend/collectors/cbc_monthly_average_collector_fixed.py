"""
Collect CBC monthly average NTD/USD exchange rates.

Official source:
https://data.gov.tw/dataset/7232
Official API:
https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Month

The dataset defines monthly values as the geometric average of daily
interbank closing rates. This script saves raw data and filters 2021-2025
into a separate processed file.
"""

import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
PROCESSED_DIR = ROOT / "data" / "processed"
RAW_FILE = RAW_DIR / "cbc_usd_twd_monthly_average.json"
PROCESSED_FILE = PROCESSED_DIR / "cbc_usd_twd_2021_2025.json"

API_URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Month"
START_YEAR = 2021
END_YEAR = 2025


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def main():
    print("=" * 68)
    print("CBC 月平均匯率資料收集器")
    print("=" * 68)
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
            payload = json.loads(response.read().decode("utf-8-sig"))
    except Exception as exc:
        print(f"下載失敗：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    if not isinstance(payload, list):
        print("資料格式與預期不同，停止處理。")
        print(f"收到的型態：{type(payload).__name__}")
        raise SystemExit(1)

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

    metadata = {
        "source": "中央銀行",
        "dataset_id": "7232",
        "dataset_name": "銀行間市場新臺幣對美元收盤匯率（月平均）",
        "api_url": API_URL,
        "http_status": status_code,
        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "definition": "當月每一營業日銀行間成交收盤匯率之幾何平均",
        "unit": "NTD per USD",
        "license": "政府資料開放授權條款-第1版"
    }

    RAW_FILE.write_text(
        json.dumps(
            {"metadata": metadata, "records": payload},
            ensure_ascii=False,
            indent=2
        ),
        encoding="utf-8"
    )

    selected = []
    for row in payload:
        period = str(row.get("西元年月", "")).strip()
        rate = row.get("NTD_USD")
        if len(period) != 6 or not period.isdigit():
            continue
        year = int(period[:4])
        if START_YEAR <= year <= END_YEAR and rate not in (None, ""):
            selected.append({
                "period": period,
                "year": year,
                "month": int(period[4:]),
                "ntd_per_usd": float(rate),
                "unit": "TWD/USD",
                "status": "Verified",
                "source": "CBC dataset 7232"
            })

    selected.sort(key=lambda item: item["period"])

    result = {
        "metadata": {
            **metadata,
            "period_start": f"{START_YEAR}-01",
            "period_end": f"{END_YEAR}-12",
            "record_count": len(selected)
        },
        "records": selected
    }
    PROCESSED_FILE.write_text(
        json.dumps(result, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    years = sorted({item["year"] for item in selected})
    print(f"HTTP 狀態：{status_code}")
    print(f"API 原始資料：{len(payload)} 筆")
    print(f"篩選後資料：{len(selected)} 筆")
    print(f"涵蓋年度：{years}")
    if len(selected) != 60:
        print("提醒：2021–2025 理論上應有 60 個月，請檢查缺漏月份。")
    print(f"原始資料：{RAW_FILE}")
    print(f"篩選資料：{PROCESSED_FILE}")
    print("完成。年度平均值尚未計算，避免混淆月平均與年平均。")
    print("=" * 68)


if __name__ == "__main__":
    main()
