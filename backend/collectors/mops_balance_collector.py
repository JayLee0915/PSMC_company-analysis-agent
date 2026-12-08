
import ssl
import time
import urllib.parse
import urllib.request
from pathlib import Path

# 專案路徑
ROOT = Path(__file__).resolve().parents[2]

OUTPUT_DIR = ROOT / "data" / "raw" / "mops_balance"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

URL = "https://mopsfin.twse.com.tw/compare/report"

# 三家公司
COMPANIES = {
    "2377": "2377 微星 (上市電腦及週邊設備業)",
    "2357": "2357 華碩 (上市電腦及週邊設備業)",
    "2376": "2376 技嘉 (上市電腦及週邊設備業)"
}

YEARS = range(2021, 2026)
QUARTERS = range(1, 5)

# SSL 相容設定：保留憑證鏈與主機名稱驗證
SSL_CONTEXT = ssl.create_default_context()
SSL_CONTEXT.verify_flags &= ~ssl.VERIFY_X509_STRICT

def fetch_balance_sheet(company_code, company_id, year, quarter):
    period = f"{year}Q{quarter}"
    ys = f"{year}{quarter}"

    payload = {
        "compareItem": "BalanceSheet",
        "quarter": "true",
        "ylabel": "",
        "ys": ys,
        "revenue": "true",
        "bcodeAvg": "true",
        "companyAvg": "true",
        "qnumber": "",
        "companyId": company_id
    }

    data = urllib.parse.urlencode(payload).encode("utf-8")

    request = urllib.request.Request(
        URL,
        data=data,
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": "application/x-www-form-urlencoded",
            "Referer": "https://mopsfin.twse.com.tw/"
        },
        method="POST"
    )

    for attempt in range(1, 4):
        try:
            with urllib.request.urlopen(
                request,
                timeout=60,
                context=SSL_CONTEXT
            ) as response:
                html = response.read().decode(
                    "utf-8",
                    errors="replace"
                )

            # 基本資料完整性檢查
            required_keywords = [
                "資產總額",
                "負債總額",
                "權益總額",
                "現金及約當現金"
            ]

            missing = [
                keyword
                for keyword in required_keywords
                if keyword not in html
            ]

            if missing:
                raise ValueError(
                    f"缺少必要科目：{', '.join(missing)}"
                )

            # 檢查公司代號與期間
            if company_code not in html:
                raise ValueError("HTML 未找到目標公司代號")

            if f"{year}Q{quarter}" not in html:
                raise ValueError("HTML 未找到目標財報期間")

            output_file = (
                OUTPUT_DIR /
                f"balance_sheet_{company_code}_{period}.html"
            )

            output_file.write_text(html, encoding="utf-8")

            return True, f"成功：{company_code} {period}"

        except Exception as error:
            print(
                f"  第 {attempt}/3 次失敗：{error}"
            )

            if attempt < 3:
                time.sleep(5)

    return False, f"失敗：{company_code} {period}"

def main():
    success_count = 0
    failed_count = 0
    failed_records = []

    total = len(COMPANIES) * len(YEARS) * len(QUARTERS)
    current = 0

    print("開始收集 MOPS 歷史資產負債表")
    print("=" * 55)
    print(f"預計下載：{total} 份")
    print(f"儲存位置：{OUTPUT_DIR}")
    print()

    for company_code, company_id in COMPANIES.items():
        for year in YEARS:
            for quarter in QUARTERS:
                current += 1

                period = f"{year}Q{quarter}"

                print(
                    f"[{current}/{total}] "
                    f"{company_code} {period}"
                )

                # 已存在且有內容的檔案就跳過
                output_file = (
                    OUTPUT_DIR /
                    f"balance_sheet_{company_code}_{period}.html"
                )

                if output_file.exists() and output_file.stat().st_size > 0:
                    print("  已存在，跳過")
                    success_count += 1
                    continue

                success, message = fetch_balance_sheet(
                    company_code,
                    company_id,
                    year,
                    quarter
                )

                print(f"  {message}")

                if success:
                    success_count += 1
                else:
                    failed_count += 1
                    failed_records.append(
                        f"{company_code} {period}"
                    )

                # 避免過度頻繁請求
                time.sleep(2)

    print()
    print("=" * 55)
    print("收集完成")
    print(f"總數：{total}")
    print(f"成功或已存在：{success_count}")
    print(f"失敗：{failed_count}")

    if failed_records:
        print("\n失敗清單：")
        for item in failed_records:
            print(item)

if __name__ == "__main__":
    main()