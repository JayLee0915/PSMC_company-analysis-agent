
import ssl
import time
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

PROJECT_ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "mops"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://mopsfin.twse.com.tw/compare/report"

COMPANY_ID = "2357 華碩 (上市電腦及週邊設備業)"
YEAR = 2021
QUARTER = 2

output_file = (
    OUTPUT_DIR /
    f"income_statement_2357_{YEAR}Q{QUARTER}.html"
)

payload = {
    "compareItem": "IncomeStatement",
    "quarter": "true",
    "ylabel": "",
    "ys": f"{YEAR}{QUARTER}",
    "revenue": "true",
    "bcodeAvg": "true",
    "companyAvg": "true",
    "qnumber": "",
    "companyId": COMPANY_ID,
}

headers = {
    "User-Agent": "Mozilla/5.0",
    "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
    "Accept": "text/html, */*",
    "Origin": "https://mopsfin.twse.com.tw",
    "Referer": "https://mopsfin.twse.com.tw/",
    "X-Requested-With": "XMLHttpRequest",
}

context = ssl.create_default_context()
context.verify_flags &= ~ssl.VERIFY_X509_STRICT

for attempt in range(1, 4):
    try:
        print(f"第 {attempt}/3 次嘗試取得 ASUS 2021 Q2...")

        request = Request(
            URL,
            data=urlencode(payload).encode("utf-8"),
            headers=headers,
            method="POST",
        )

        with urlopen(
            request,
            timeout=90,
            context=context
        ) as response:
            html = response.read().decode("utf-8", errors="replace")

        if (
            "2021Q2" not in html
            or "營業收入合計" not in html
            or "2357" not in html
        ):
            raise ValueError("回傳內容未通過資料驗證")

        output_file.write_text(html, encoding="utf-8")

        print("成功！")
        print(f"檔案位置：{output_file}")
        break

    except Exception as error:
        print(f"失敗：{type(error).__name__}: {error}")

        if attempt < 3:
            print("等待 10 秒後重試...")
            time.sleep(10)

else:
    print("三次嘗試均失敗，請稍後再試。")
