"""
Collect official annual NTD/USD exchange-rate data from the CBC API.

SSL compatibility note:
The CBC endpoint may present a certificate chain that fails Python's strict
X.509 format checks (e.g. missing Subject Key Identifier). This collector
keeps certificate-chain and hostname verification enabled, while disabling
only VERIFY_X509_STRICT, matching the compatibility approach used elsewhere
in this project.
"""

import json
import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUTPUT_FILE = OUTPUT_DIR / "cbc_usd_twd_annual.json"

API_URL = "https://cpx.cbc.gov.tw/API/DataAPI/Get?FileName=BP01Y01en"


def create_ssl_context():
    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def main():
    print("=" * 64)
    print("Company Analysis Agent - CBC Economic Data Collector")
    print("=" * 64)
    print("資料項目：新臺幣兌美元匯率（年資料）")
    print("資料來源：中央銀行統計資料庫 API")
    print("SSL：保留憑證鏈與主機名稱驗證，僅停用嚴格 X.509 格式檢查")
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
        print("原始資料未被修改。請把錯誤訊息貼給我。")
        raise SystemExit(1)

    try:
        payload = json.loads(raw_text)
    except json.JSONDecodeError:
        print("\nAPI 回應不是有效 JSON。")
        print("回應前 1000 字元：")
        print(raw_text[:1000])
        raise SystemExit(1)

    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    output = {
        "metadata": {
            "source": "Central Bank of the Republic of China (Taiwan)",
            "dataset": "NTD-USD Exchange Rates - Annual",
            "item_code": "BP01Y01en",
            "api_url": API_URL,
            "http_status": status_code,
            "retrieved_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "note": "Raw API payload. Certificate-chain and hostname verification remain enabled."
        },
        "payload": payload
    }

    OUTPUT_FILE.write_text(
        json.dumps(output, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )

    print("\n下載成功")
    print(f"HTTP 狀態：{status_code}")
    print(f"回應型態：{type(payload).__name__}")

    if isinstance(payload, dict):
        print(f"頂層欄位：{list(payload.keys())}")
        for key, value in payload.items():
            if isinstance(value, list):
                print(f"  {key}: list，筆數 {len(value)}")
                if value:
                    print(f"  {key} 第一筆：{str(value[0])[:500]}")
            elif isinstance(value, dict):
                print(f"  {key}: dict，欄位 {list(value.keys())[:15]}")
            else:
                print(f"  {key}: {str(value)[:200]}")
    elif isinstance(payload, list):
        print(f"資料筆數：{len(payload)}")
        if payload:
            print(f"第一筆資料：{str(payload[0])[:500]}")

    print(f"\n原始資料已保存：{OUTPUT_FILE}")
    print("目前只完成下載與保存，尚未計算或產生經濟分析結論。")
    print("=" * 64)


if __name__ == "__main__":
    main()
