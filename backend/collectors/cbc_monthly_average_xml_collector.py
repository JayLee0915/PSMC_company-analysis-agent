"""
Collect CBC monthly average NTD/USD exchange rates from XML.

The CBC endpoint responds with XML (not JSON):
https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Month

This script parses XML, filters 2021-2025, and writes raw + processed JSON.
"""

import json
import ssl
import urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
PROCESSED_DIR = ROOT / "data" / "processed"
RAW_FILE = RAW_DIR / "cbc_usd_twd_monthly_average_raw.xml"
PROCESSED_FILE = PROCESSED_DIR / "cbc_usd_twd_2021_2025.json"

API_URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Month"
START_YEAR = 2021
END_YEAR = 2025

NS = {"cbc": "http://schemas.datacontract.org/2004/07/CPX.Models"}


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def main():
    print("=" * 68)
    print("CBC 月平均匯率 XML 收集器")
    print("=" * 68)
    print(f"API：{API_URL}")

    request = urllib.request.Request(
        API_URL,
        headers={
            "User-Agent": "Mozilla/5.0 CompanyAnalysisAgent/1.0",
            "Accept": "application/xml, text/xml, */*"
        }
    )
    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=create_ssl_context())
    )

    try:
        with opener.open(request, timeout=45) as response:
            status_code = response.status
            content_type = response.headers.get("Content-Type", "")
            xml_bytes = response.read()
    except Exception as exc:
        print(f"下載失敗：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    if not xml_bytes.strip():
        print("API 回傳空內容，停止處理。")
        raise SystemExit(1)

    try:
        root = ET.fromstring(xml_bytes)
    except ET.ParseError as exc:
        print(f"XML 解析失敗：{exc}")
        print(xml_bytes[:1000].decode("utf-8", errors="replace"))
        raise SystemExit(1)

    records = []
    for node in root.findall("cbc:FTDOpenData016", NS):
        period = (node.findtext("cbc:西元年月", default="", namespaces=NS)).strip()
        rate_text = (node.findtext("cbc:NTD_USD", default="", namespaces=NS)).strip()

        if len(period) != 6 or not period.isdigit() or not rate_text:
            continue

        year = int(period[:4])
        if START_YEAR <= year <= END_YEAR:
            try:
                rate = float(rate_text)
            except ValueError:
                continue
            records.append({
                "period": period,
                "year": year,
                "month": int(period[4:]),
                "ntd_per_usd": rate,
                "unit": "TWD per USD",
                "status": "Verified",
                "source": "Central Bank of the Republic of China (Taiwan), dataset 7232"
            })

    records.sort(key=lambda item: item["period"])

    RAW_DIR.mkdir(parents=True, exist_ok=True)
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    RAW_FILE.write_bytes(xml_bytes)

    metadata = {
        "source": "中央銀行",
        "dataset_id": "7232",
        "dataset_name": "銀行間市場新臺幣對美元收盤匯率（月平均）",
        "api_url": API_URL,
        "http_status": status_code,
        "content_type": content_type,
        "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "definition": "當月每日銀行間成交收盤匯率之幾何平均",
        "unit": "TWD per USD",
        "period_start": f"{START_YEAR}-01",
        "period_end": f"{END_YEAR}-12",
        "record_count": len(records)
    }

    PROCESSED_FILE.write_text(
        json.dumps({"metadata": metadata, "records": records},
                   ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    years = sorted({row["year"] for row in records})
    print(f"HTTP 狀態：{status_code}")
    print(f"Content-Type：{content_type}")
    print(f"XML 原始筆數：{len(root)}")
    print(f"2021–2025 筆數：{len(records)}")
    print(f"涵蓋年度：{years}")
    if len(records) != 60:
        print("提醒：預期 60 個月份，請檢查資料涵蓋範圍或缺漏。")
    else:
        print("月份數量完整：60/60")
    if records:
        print(f"第一筆：{records[0]}")
        print(f"最後一筆：{records[-1]}")
    print(f"原始 XML：{RAW_FILE}")
    print(f"處理後 JSON：{PROCESSED_FILE}")
    print("注意：本程式尚未計算年度平均，避免混淆月平均與年平均。")
    print("=" * 68)


if __name__ == "__main__":
    main()
