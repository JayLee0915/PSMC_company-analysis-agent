"""
Diagnose the CBC monthly exchange-rate endpoint without assuming JSON.

Prints HTTP status, response headers, and a short response preview.
Saves the exact response body for inspection.
"""

import ssl
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "data" / "raw" / "pestel" / "economic"
OUT_FILE = OUT_DIR / "cbc_month_endpoint_response.txt"

URL = "https://cpx.cbc.gov.tw/api/OpenData/FTDOpenData_Month"


def main():
    print("=" * 68)
    print("CBC API 回應診斷")
    print("=" * 68)
    print(f"網址：{URL}")

    context = ssl.create_default_context()
    if hasattr(ssl, "VERIFY_X509_STRICT"):
        context.verify_flags &= ~ssl.VERIFY_X509_STRICT

    request = urllib.request.Request(
        URL,
        headers={
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                          "AppleWebKit/537.36 Chrome/120.0 Safari/537.36",
            "Accept": "application/json, text/plain, */*",
            "Referer": "https://www.cbc.gov.tw/"
        }
    )

    opener = urllib.request.build_opener(
        urllib.request.HTTPSHandler(context=context)
    )

    try:
        with opener.open(request, timeout=45) as response:
            status = response.status
            final_url = response.geturl()
            headers = dict(response.headers.items())
            body = response.read()
    except Exception as exc:
        print(f"連線錯誤：{type(exc).__name__}: {exc}")
        raise SystemExit(1)

    encoding = "utf-8"
    content_type = next(
        (v for k, v in headers.items() if k.lower() == "content-type"),
        "未提供"
    )
    try:
        body_text = body.decode("utf-8-sig")
    except UnicodeDecodeError:
        body_text = body.decode("big5", errors="replace")
        encoding = "big5 (fallback)"

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    OUT_FILE.write_text(body_text, encoding="utf-8")

    print(f"\nHTTP 狀態：{status}")
    print(f"最後網址：{final_url}")
    print(f"Content-Type：{content_type}")
    print(f"回應大小：{len(body)} bytes")
    print(f"解碼方式：{encoding}")
    print("\n回應前 1500 字元：")
    print("-" * 68)
    print(body_text[:1500] if body_text else "[回應本文為空]")
    print("-" * 68)
    print(f"\n完整回應已存到：{OUT_FILE}")
    print("請把終端機輸出貼給我；不要貼任何 API 金鑰。")


if __name__ == "__main__":
    main()
