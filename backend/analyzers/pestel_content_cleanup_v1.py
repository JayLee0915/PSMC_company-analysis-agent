#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
PESTEL Content Cleanup V1
Run from the project root:
    python backend/analyzers/pestel_content_cleanup_v1.py

Creates a timestamped backup before modifying pestel_analysis.json.
Does not call any LLM/API and does not modify evidence files.
"""
import json
import shutil
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ANALYSIS_PATH = ROOT / "data" / "processed" / "pestel_analysis.json"
CBC_PATH = ROOT / "data" / "processed" / "cbc_usd_twd_annual_summary.json"

def load_json(path: Path):
    if not path.exists():
        raise FileNotFoundError(f"找不到檔案：{path}")
    with path.open("r", encoding="utf-8") as f:
        return json.load(f)

def main():
    analysis = load_json(ANALYSIS_PATH)
    cbc = load_json(CBC_PATH)

    records = cbc.get("records", [])
    if not records:
        raise ValueError("CBC 摘要沒有 records，停止修改。")

    by_year = {int(r["year"]): r for r in records}
    required_years = {2021, 2022, 2023, 2024, 2025}
    if not required_years.issubset(by_year):
        raise ValueError("CBC 摘要缺少 2021–2025 年資料，停止修改。")

    factors = {f.get("factor"): f for f in analysis.get("factors", [])}
    changes = []

    # 1. Political: separate policy facts from MSI-specific implications.
    political = factors.get("Political")
    if political:
        for item in political.get("items", []):
            title = item.get("title", "")
            facts = item.get("source_facts", [])
            if title == "台灣戰略性高科技貨品出口管制":
                item["source_facts"] = [
                    "經濟部《戰略性高科技貨品輸出入管理辦法》規範戰略性高科技貨品輸出入；符合規範的貨品出口前須向主管機關申請輸出許可。"
                ]
                item["msi_implication"] = (
                    "微星銷售電腦、顯示卡及高效能運算相關硬體；但目前沒有產品層級證據可確認哪些產品落入管制清單。"
                    "若特定產品或交易符合管制條件，可能增加出口審查、文件及交貨安排成本，並須依產品規格、目的地與交易對象逐項確認。"
                )
                changes.append("Political/Taiwan export: split source fact and MSI implication")
            elif title == "美國對中國先進運算晶片與半導體相關產品的出口管制":
                item["source_facts"] = [
                    "美國商務部工業安全局（BIS）自2022年起對特定先進運算晶片、含有受管制晶片的電腦產品，以及部分半導體製造設備實施出口管制；2023年及2024年又發布更新與補充規則，調整管制範圍及合規要求。"
                ]
                item["msi_implication"] = (
                    "微星銷售顯示卡、電腦及相關硬體，但目前缺乏公開資料確認其具體產品使用哪些受美國出口管制規範的晶片。"
                    "若產品規格、最終用途、目的地或交易對象符合管制條件，可能增加出口許可、客戶審查、供應鏈調整及市場銷售限制風險。"
                )
                changes.append("Political/BIS: split source fact and MSI implication")

    # 2. Economic: title must reflect the 2025 reversal, not continuous depreciation.
    economic = factors.get("Economic")
    if economic:
        economic["executive_summary"] = (
            "2021至2024年新臺幣兌美元年平均匯率逐年上升，代表新臺幣相對美元走弱；"
            "2025年年平均匯率降至31.1916，較2024年下降約2.86%，代表新臺幣轉為升值。"
            "本摘要數值為12個月央行月平均匯率的算術平均，屬本專案計算值，並非央行官方年度平均匯率。"
            "匯率變動可能同時影響美元計價零組件成本與海外收入折算，但微星的淨影響仍取決於外幣曝險、避險安排及收入與成本結構，現有資料不足以量化。"
        )
        for item in economic.get("items", []):
            if item.get("title") == "台幣持續貶值對進口成本與毛利的影響":
                item["title"] = "2021至2024年新臺幣走弱對進口成本與毛利的潛在影響"
                item["source_facts"] = [
                    f"{year}年12個月央行月平均匯率的算術平均為{by_year[year]['annual_mean_of_monthly_averages']} TWD/USD。"
                    + (
                        f" 年增{by_year[year]['yoy_change_percent']:.2f}%。"
                        if by_year[year].get("yoy_change_percent") is not None else ""
                    )
                    for year in (2021, 2022, 2023, 2024)
                ]
                item["source_facts"].append(
                    "上述年度數值為本專案計算的12個月月平均匯率算術平均，不是央行官方年度平均匯率。"
                )
                item["msi_implication"] = (
                    "若微星有美元計價零組件採購，TWD/USD上升可能提高以新臺幣衡量的採購成本；"
                    "但實際毛利影響仍取決於採購幣別、海外收入幣別、定價能力及避險安排，現有資料不足以量化。"
                )
                changes.append("Economic: rename 2021–2024 FX item and clarify calculation method")
            elif item.get("title") == "2025年新臺幣升值對成本與收入的雙向效應":
                r24, r25 = by_year[2024], by_year[2025]
                mean24 = float(r24["annual_mean_of_monthly_averages"])
                mean25 = float(r25["annual_mean_of_monthly_averages"])
                yoy25 = float(r25["yoy_change_percent"])
                item["source_facts"] = [
                    f"2025年12個月央行月平均匯率的算術平均為{mean25:.4f} TWD/USD；2024年為{mean24:.4f} TWD/USD，年變動為{yoy25:.2f}%。",
                    "TWD/USD下降代表每美元可兌換的新臺幣減少，即新臺幣相對美元升值。",
                    "上述年度數值為本專案計算的12個月月平均匯率算術平均，不是央行官方年度平均匯率。"
                ]
                item["msi_implication"] = (
                    "新臺幣升值可能降低部分美元計價進口零組件的台幣成本；同時也可能降低海外美元收入折算為台幣的金額。"
                    "兩種效果的淨影響取決於微星實際外幣曝險、收入與成本幣別結構及避險安排，不能僅由年平均匯率判定。"
                )
                changes.append("Economic: normalize 2025 FX facts and precision")

        # Update source provenance notes without inventing a URL.
        for item in economic.get("items", []):
            for ref in item.get("evidence_refs", []):
                if ref.get("evidence_id") == "cbc-usd-twd-annual-summary":
                    ref["source_name"] = "中央銀行月平均匯率資料（dataset 7232）；年度摘要為本專案計算"
                    ref["note"] = (
                        "引用 data/processed/cbc_usd_twd_annual_summary.json。"
                        "年度值為12個月央行月平均匯率的算術平均，非央行官方年度平均；"
                        "來源網址尚未提供，請在 collector/evidence metadata 補入央行原始資料URL。"
                    )
        changes.append("Economic: clarify CBC provenance note; no URL fabricated")

    if not changes:
        print("沒有找到可套用的目標項目，未修改檔案。")
        return

    stamp = datetime.now(timezone.utc).strftime("%Y%m%d_%H%M%S")
    backup = ANALYSIS_PATH.with_name(f"pestel_analysis.pre_cleanup_{stamp}.json")
    shutil.copy2(ANALYSIS_PATH, backup)

    analysis.setdefault("metadata", {})["content_cleanup"] = {
        "version": "PESTEL Content Cleanup V1",
        "completed_at": datetime.now(timezone.utc).isoformat(),
        "changes": changes,
        "note": "Deterministic cleanup; no LLM/API call; original evidence files unchanged."
    }

    temp_path = ANALYSIS_PATH.with_suffix(".json.tmp")
    with temp_path.open("w", encoding="utf-8") as f:
        json.dump(analysis, f, ensure_ascii=False, indent=2)
        f.write("\n")
    temp_path.replace(ANALYSIS_PATH)

    print("PESTEL Content Cleanup V1 完成")
    print(f"套用修改：{len(changes)} 項")
    for change in changes:
        print(f"- {change}")
    print(f"備份：{backup.relative_to(ROOT)}")
    print(f"更新：{ANALYSIS_PATH.relative_to(ROOT)}")
    print("未呼叫 Groq/Gemini；未修改 CBC 或 evidence seed 檔案。")

if __name__ == "__main__":
    main()
