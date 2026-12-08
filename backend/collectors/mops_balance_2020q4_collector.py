
import time
import ssl
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.parse import urlencode

PROJECT_ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "mops"

URL = "https://mopsfin.twse.com.tw/compare/report"

COMPANIES = {
    "2357": "2357 華碩 (上市電腦及週邊設備業)",
    "2376": "2376 技嘉 (上市電腦及週邊設備業)",
    "2377": "2377 微星 (上市電腦及週邊設備業)",
}

YEAR = 2020
QUARTER = 4


def create_ssl_context():
    context = ssl.create_default_context()
    context.verify_flags &= ~ssl.VERIFY_X509_STRICT
    return context


def fetch_balance_sheet(company_code, company_id):
    payload = {
        "compareItem": "BalanceSheet",
        "quarter": "true",
        "ylabel": "",
        "ys": f"{YEAR}{QUARTER}",
        "revenue": "true",
        "bcodeAvg": "true",
        "companyAvg": "true",
        "qnumber": "",
        "companyId": company_id,
    }

    data = urlencode(payload).encode("utf-8")

    request = Request(
        URL,
        data=data,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": "https://mopsfin.twse.com.tw/",
        },
        method="POST",
    )

    context = create_ssl_context()

    with urlopen(
        request,
        timeout=90,
        context=context,
    ) as response:
        return response.read().decode("utf-8", errors="replace")


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

    success = 0
    failed = 0

    print("開始收集 2020Q4 資產負債表")
    print("資料來源：MOPS")

    for company_code, company_id in COMPANIES.items():
        filename = (
            f"balance_sheet_{company_code}_"
            f"{YEAR}Q{QUARTER}.html"
        )

        output_file = OUTPUT_DIR / filename

        if output_file.exists():
            print(f"[略過] 已存在：{filename}")
            success += 1
            continue

        try:
            html = fetch_balance_sheet(
                company_code,
                company_id,
            )

            if (
                company_code not in html
                or "2020Q4" not in html
                or "資產總額" not in html
            ):
                raise ValueError(
                    "回應內容缺少公司代號、期間或資產總額"
                )

            output_file.write_text(
                html,
                encoding="utf-8",
            )

            print(f"[成功] {filename}")
            success += 1

        except Exception as error:
            print(f"[失敗] {company_code}: {error}")
            failed += 1

        time.sleep(2)

    print("\n========== 收集結果 ==========")
    print(f"成功或已存在：{success}")
    print(f"失敗：{failed}")
    print(f"儲存位置：{OUTPUT_DIR}")


if __name__ == "__main__":
    main()
