
import ssl
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

# ==========================================
# 1. 查詢設定
# ==========================================

COMPANY_CODE = "2376"
COMPANY_NAME = "技嘉"
COMPANY_ID = "2376 技嘉 (上市電腦及週邊設備業)"

YEAR = 2025
QUARTER = 3

YEAR_SEASON = f"{YEAR}{QUARTER}"
EXPECTED_PERIOD = f"{YEAR}Q{QUARTER}"

URL = "https://mopsfin.twse.com.tw/compare/report"

PAYLOAD = {
    "compareItem": "IncomeStatement",
    "quarter": "true",
    "ylabel": "",
    "ys": YEAR_SEASON,
    "revenue": "true",
    "bcodeAvg": "true",
    "companyAvg": "true",
    "qnumber": "",
    "companyId": COMPANY_ID,
}

# ==========================================
# 2. 建立 POST 請求
# ==========================================

request = Request(
    URL,
    data=urlencode(PAYLOAD).encode("utf-8"),
    headers={
        "User-Agent": "Mozilla/5.0",
        "Content-Type": "application/x-www-form-urlencoded; charset=UTF-8",
        "Accept": "text/html, */*",
        "Origin": "https://mopsfin.twse.com.tw",
        "Referer": "https://mopsfin.twse.com.tw/",
        "X-Requested-With": "XMLHttpRequest",
    },
    method="POST",
)

# ==========================================
# 3. SSL 設定
# ==========================================

context = ssl.create_default_context()
context.verify_flags &= ~ssl.VERIFY_X509_STRICT

# ==========================================
# 4. 發送請求
# ==========================================

try:
    print("正在取得 MOPS 歷史財報...")
    print(f"公司：{COMPANY_NAME} ({COMPANY_CODE})")
    print(f"期間：{EXPECTED_PERIOD}")
    print("報表：綜合損益表")
    print("-" * 45)

    with urlopen(request, timeout=30, context=context) as response:
        html = response.read().decode("utf-8", errors="replace")
        print("HTTP 狀態碼：", response.status)

    print("HTML 長度：", len(html), "字元")

    # ======================================
    # 5. 驗證資料
    # ======================================

    checks = {
        "公司代號": COMPANY_CODE,
        "公司名稱": COMPANY_NAME,
        "報表期間": EXPECTED_PERIOD,
        "營業收入科目": "營業收入合計",
    }

    print("\n===== 資料驗證 =====")

    all_passed = True

    for name, keyword in checks.items():
        passed = keyword in html

        print(
            ("[成功] " if passed else "[失敗] ") + name
        )

        if not passed:
            all_passed = False

    # ======================================
    # 6. 儲存原始資料
    # ======================================

    project_root = Path(__file__).resolve().parents[2]

    output_dir = project_root / "data" / "raw"
    output_dir.mkdir(parents=True, exist_ok=True)

    output_file = (
        output_dir
        / f"mops_test_{COMPANY_CODE}_{EXPECTED_PERIOD}.html"
    )

    output_file.write_text(html, encoding="utf-8")

    print("\n原始資料已儲存：")
    print(output_file)

    # ======================================
    # 7. 測試結果
    # ======================================

    print("\n===== 測試結果 =====")

    if all_passed:
        print("成功！已取得技嘉的歷史財報。")
    else:
        print("資料驗證未完全通過。")
        print("\n回傳內容前 500 字：")
        print(html[:500])

except Exception as error:
    print("\n資料取得失敗：")
    print(type(error).__name__, error)