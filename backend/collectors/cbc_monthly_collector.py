"""
Collect official monthly NTD/USD exchange-rate data from the CBC API.

The annual dataset BP01Y01en is archived through 2011. This collector uses
the monthly dataset BP01M01en and saves it separately for inspection.
"""

import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUTPUT_FILE = OUTPUT_DIR / "cbc_usd_twd_monthly.json"

ITEM_CODE = "BP01M01en"
API_URL = f"https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName={ITEM_CODE}"


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def main():
    print("=" * 64)
    print("Company Analysis Agent - CBC Monthly Exchange Rate Collector")
    print("=" * 64)
    print("資料項目：新臺幣兌美元匯率（月資料）")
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
        with opener.open(request, timeout=30) as response:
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
    output = {
        "metadata": {
            "source": "Central Bank of the Republic of China (Taiwan)",
            "dataset": "NTD-USD Exchange Rates - Monthly",
            "item_code": ITEM_CODE,
            "api_url": API_URL,
            "http_status": status_code,
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds")
        },
        "payload": payload
    }
    OUTPUT_FILE.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    meta = payload.get("meta", {})
    data = payload.get("data", {})
    datasets = data.get("dataSets", [])
    structure = data.get("structure", {})

    print("\n下載成功")
    print(f"HTTP 狀態：{status_code}")
    print(f"資料集標題：{meta.get('title')}")
    print(f"最後更新：{meta.get('last_updated')}")
    print(f"單位：{meta.get('units')}")
    print(f"資料筆數：{len(datasets) if isinstance(datasets, list) else '非列表'}")

    if isinstance(datasets, list) and datasets:
        print(f"第一筆資料：{datasets[0]}")
        print(f"最後一筆資料：{datasets[-1]}")
    print(f"欄位結構：{list(structure.keys())}")
    print(f"\n原始資料已保存：{OUTPUT_FILE}")
    print("目前只完成下載，尚未產生分析結論。")
    print("=" * 64)


if __name__ == "__main__":
    main()
