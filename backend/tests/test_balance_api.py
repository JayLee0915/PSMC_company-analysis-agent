
import ssl
import urllib.parse
import urllib.request
from pathlib import Path

url = "https://mopsfin.twse.com.tw/compare/report"

payload = {
    "compareItem": "BalanceSheet",
    "quarter": "true",
    "ylabel": "",
    "ys": "20254",
    "revenue": "true",
    "bcodeAvg": "true",
    "companyAvg": "true",
    "qnumber": "",
    "companyId": "2357 華碩 (上市電腦及週邊設備業)"
}

data = urllib.parse.urlencode(payload).encode("utf-8")

request = urllib.request.Request(
    url,
    data=data,
    headers={
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/x-www-form-urlencoded",
        "Referer": "https://mopsfin.twse.com.tw/"
    },
    method="POST"
)

context = ssl.create_default_context()
context.verify_flags &= ~ssl.VERIFY_X509_STRICT

try:
    with urllib.request.urlopen(
        request,
        timeout=60,
        context=context
    ) as response:
        html = response.read().decode("utf-8", errors="replace")

    # 儲存原始 HTML
    root = Path(__file__).resolve().parents[2]
    output_dir = root / "data" / "raw" / "mops_balance"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = output_dir / "test_balance_2357_2025Q4.html"
    output_file.write_text(html, encoding="utf-8")

    print("HTTP 請求成功")
    print("HTML 長度：", len(html))
    print("HTML 表格數量：", html.count("<table"))
    print("華碩：", "華碩" in html)
    print("2025Q4：", "2025Q4" in html)

    keywords = [
        "現金及約當現金",
        "資產總計",
        "負債總計",
        "權益總計",
        "存貨",
        "應收帳款"
    ]

    print("\n重要科目檢查：")

    for keyword in keywords:
        print(f"{keyword}：{'找到' if keyword in html else '未找到'}")

    print("\n原始 HTML 已儲存：")
    print(output_file)

except Exception as error:
    print("請求失敗：", error)
