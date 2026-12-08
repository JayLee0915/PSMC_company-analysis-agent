
import ssl
import time
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen


# ==========================================
# 1. 專案與查詢設定
# ==========================================

URL = "https://mopsfin.twse.com.tw/compare/report"

COMPANIES = {
    "2377": {
        "name": "MSI",
        "company_id": "2377 微星 (上市電腦及週邊設備業)",
    },
    "2357": {
        "name": "ASUS",
        "company_id": "2357 華碩 (上市電腦及週邊設備業)",
    },
    "2376": {
        "name": "GIGABYTE",
        "company_id": "2376 技嘉 (上市電腦及週邊設備業)",
    },
}

YEARS = range(2021, 2026)
QUARTERS = range(1, 5)

# 每次請求間隔秒數，避免短時間大量請求
REQUEST_INTERVAL = 2

# 專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 原始資料儲存位置
OUTPUT_DIR = PROJECT_ROOT / "data" / "raw" / "mops"

OUTPUT_DIR.mkdir(parents=True, exist_ok=True)


# ==========================================
# 2. SSL 設定
# ==========================================

SSL_CONTEXT = ssl.create_default_context()

# 暫時相容目前遇到的憑證格式問題。
# 仍保留憑證鏈與主機名稱驗證。
SSL_CONTEXT.verify_flags &= ~ssl.VERIFY_X509_STRICT


# ==========================================
# 3. 建立查詢請求
# ==========================================

def build_request(company_code, company_info, year, quarter):

    year_season = f"{year}{quarter}"

    payload = {
        "compareItem": "IncomeStatement",
        "quarter": "true",
        "ylabel": "",
        "ys": year_season,
        "revenue": "true",
        "bcodeAvg": "true",
        "companyAvg": "true",
        "qnumber": "",
        "companyId": company_info["company_id"],
    }

    request = Request(
        URL,
        data=urlencode(payload).encode("utf-8"),
        headers={
            "User-Agent": "Mozilla/5.0",
            "Content-Type": (
                "application/x-www-form-urlencoded; charset=UTF-8"
            ),
            "Accept": "text/html, */*",
            "Origin": "https://mopsfin.twse.com.tw",
            "Referer": "https://mopsfin.twse.com.tw/",
            "X-Requested-With": "XMLHttpRequest",
        },
        method="POST",
    )

    return request


# ==========================================
# 4. 蒐集單筆財報
# ==========================================

def collect_report(company_code, company_info, year, quarter):

    period = f"{year}Q{quarter}"

    filename = (
        f"income_statement_{company_code}_{period}.html"
    )

    output_file = OUTPUT_DIR / filename

    # 已有檔案就跳過，方便中斷後繼續執行
    if output_file.exists():
        print(f"[跳過] {company_code} {period}：檔案已存在")
        return "skipped"

    request = build_request(
        company_code,
        company_info,
        year,
        quarter,
    )

    try:
        with urlopen(
            request,
            timeout=30,
            context=SSL_CONTEXT,
        ) as response:

            html = response.read().decode(
                "utf-8",
                errors="replace",
            )

            if response.status != 200:
                print(
                    f"[失敗] {company_code} {period}："
                    f"HTTP {response.status}"
                )
                return "failed"

        # 檢查是否被網站安全機制擋下
        blocked_messages = [
            "FOR SECURITY REASONS",
            "因為安全性考量",
        ]

        if any(message in html for message in blocked_messages):
            print(
                f"[失敗] {company_code} {period}："
                "遭網站安全機制阻擋"
            )
            return "failed"

        # 檢查是否真的取得指定公司的指定季度
        expected_values = [
            company_code,
            f"{year}Q{quarter}",
            "營業收入合計",
        ]

        missing = [
            value
            for value in expected_values
            if value not in html
        ]

        if missing:
            print(
                f"[失敗] {company_code} {period}："
                f"資料驗證未通過，缺少 {missing}"
            )
            return "failed"

        # 儲存原始 HTML
        output_file.write_text(
            html,
            encoding="utf-8",
        )

        print(
            f"[成功] {company_code} "
            f"{company_info['name']} {period}"
        )

        return "success"

    except Exception as error:

        print(
            f"[錯誤] {company_code} {period}："
            f"{type(error).__name__}: {error}"
        )

        return "failed"


# ==========================================
# 5. 主程式
# ==========================================

def main():

    total = (
        len(COMPANIES)
        * len(YEARS)
        * len(QUARTERS)
    )

    success_count = 0
    failed_count = 0
    skipped_count = 0

    current = 0

    print("=" * 55)
    print("MOPS 歷史財報蒐集器")
    print("報表：綜合損益表")
    print("公司：MSI、ASUS、GIGABYTE")
    print("期間：2021～2025 年")
    print(f"預計查詢：{total} 筆")
    print("=" * 55)

    for company_code, company_info in COMPANIES.items():

        print(
            f"\n開始蒐集："
            f"{company_info['name']} ({company_code})"
        )

        for year in YEARS:

            for quarter in QUARTERS:

                current += 1

                print(
                    f"\n[{current}/{total}] "
                    f"查詢 {company_code} "
                    f"{year}Q{quarter}"
                )

                result = collect_report(
                    company_code,
                    company_info,
                    year,
                    quarter,
                )

                if result == "success":
                    success_count += 1

                elif result == "skipped":
                    skipped_count += 1

                else:
                    failed_count += 1

                # 每次請求之間稍作等待
                time.sleep(REQUEST_INTERVAL)

    # ======================================
    # 6. 顯示統計
    # ======================================

    print("\n" + "=" * 55)
    print("蒐集作業完成")
    print("=" * 55)

    print(f"預計查詢：{total} 筆")
    print(f"成功取得：{success_count} 筆")
    print(f"失敗筆數：{failed_count} 筆")
    print(f"跳過筆數：{skipped_count} 筆")

    print("\n資料儲存位置：")
    print(OUTPUT_DIR)


if __name__ == "__main__":
    main()
