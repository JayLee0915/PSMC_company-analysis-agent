import json
from pathlib import Path
from datetime import datetime

path = Path("data/processed/pestel_evidence_seed.json")

if not path.exists():
    raise FileNotFoundError(
        f"找不到 {path}。請確認你是在 company-analysis-agent 專案根目錄執行。"
    )

data = json.loads(path.read_text(encoding="utf-8"))
topic = "美國對中國先進運算晶片與半導體相關產品的出口管制"

if any(item.get("topic") == topic for item in data.get("evidence", [])):
    print("這筆政治面向證據已存在，未重複新增。")
else:
    data.setdefault("evidence", []).append({
        "factor": "Political",
        "topic": topic,
        "fact": (
            "美國商務部工業安全局（BIS）自2022年起對特定先進運算晶片、"
            "含有受管制晶片的電腦產品，以及部分半導體製造設備實施出口管制；"
            "2023年及2024年又發布更新與補充規則，調整管制範圍及合規要求。"
        ),
        "published_or_updated": "主要政策節點：2022-10-07、2023-10-17、2024-12-02",
        "source_name": "美國商務部工業安全局（BIS）",
        "source_url": "https://www.bis.gov/press-release/bis-updated-public-information-page-export-controls-imposed-advanced-computing-semiconductor",
        "additional_sources": [
            "https://www.bis.gov/press-release/commerce-releases-clarifications-export-control-rules-restrict-prcs-access-advanced-computing",
            "https://www.bis.gov/press-release/commerce-strengthens-export-controls-restrict-chinas-capability-produce-advanced-semiconductors-military"
        ],
        "relevance_to_msi": (
            "微星銷售顯示卡、電腦及相關硬體，部分產品可能使用美國原產或受美國出口管制規範的晶片。"
            "若產品規格、最終用途、目的地或交易對象符合管制條件，可能增加出口許可、客戶審查、"
            "供應鏈調整及市場銷售限制的風險。"
        ),
        "interpretation_type": "Geopolitical and trade-policy risk",
        "limitations": (
            "不能推定微星所有顯示卡、筆電或桌機都受到限制。BIS規則有特定技術門檻、"
            "產品分類、目的地及最終用途條件；必須逐項核對產品規格與交易情境。"
            "本證據說明的是政策風險，不代表已證實微星遭受直接禁運或營收損失。"
        ),
        "quality": "Verified policy source; MSI-specific exposure not yet verified"
    })
    data["generated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    print("已新增 Political 證據：美國對中國先進運算晶片與半導體相關產品的出口管制")

counts = {}
for item in data.get("evidence", []):
    counts[item.get("factor", "Unknown")] = counts.get(item.get("factor", "Unknown"), 0) + 1

print(f"目前 PESTEL 證據：{len(data.get('evidence', []))} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    print(f"{factor}: {counts.get(factor, 0)} 筆")
print(f"更新檔案：{path}")
