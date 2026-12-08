import json
from pathlib import Path
from datetime import datetime

path = Path("data/processed/pestel_evidence_seed.json")

if not path.exists():
    raise FileNotFoundError(
        f"找不到 {path}。請確認你是在 company-analysis-agent 專案根目錄執行。"
    )

data = json.loads(path.read_text(encoding="utf-8"))
evidence = data.setdefault("evidence", [])

new_items = [
    {
        "factor": "Legal",
        "topic": "歐盟RoHS有害物質限制要求",
        "fact": (
            "歐盟RoHS指令2011/65/EU限制電子電機設備中鉛、汞、鎘、六價鉻、"
            "多溴聯苯、多溴二苯醚及特定鄰苯二甲酸酯等受限物質的使用，"
            "產品須符合適用的均質材料濃度限值及相關符合性要求。"
        ),
        "published_or_updated": "指令2011/65/EU；後續修正與豁免依歐盟官方法規資料庫更新",
        "source_name": "歐盟 EUR-Lex：Directive 2011/65/EU (RoHS)",
        "source_url": "https://eur-lex.europa.eu/eli/dir/2011/65/oj",
        "relevance_to_msi": (
            "微星銷售主機板、顯示卡、筆記型電腦、桌上型電腦及周邊等電子電機產品；"
            "若產品投放歐盟市場，需管理材料成分、供應商聲明、技術文件及符合性要求。"
        ),
        "interpretation_type": "Product compliance requirement",
        "limitations": (
            "具體適用範圍、豁免條款與限值須依產品類別、用途及最新修法確認；"
            "本筆說明法規要求，不代表微星曾違規或其產品不符合規定。"
        ),
        "quality": "Verified official regulation; product-level compliance not independently audited"
    },
    {
        "factor": "Legal",
        "topic": "歐盟WEEE電子電機設備廢棄物責任",
        "fact": (
            "歐盟WEEE指令2012/19/EU建立電子電機設備廢棄物的收集、回收及處理制度，"
            "並對生產者延伸責任、標示及會員國登記等事項設有要求。"
        ),
        "published_or_updated": "2012-07-24公布；適用情況須依各會員國轉置法規",
        "source_name": "歐盟 EUR-Lex：Directive 2012/19/EU (WEEE)",
        "source_url": "https://eur-lex.europa.eu/eli/dir/2012/19/oj",
        "relevance_to_msi": (
            "微星電子產品銷往歐洲市場時，可能涉及各國生產者責任登記、回收費用、"
            "產品標示及廢電子設備回收安排，影響產品上市與售後合規作業。"
        ),
        "interpretation_type": "Extended producer responsibility",
        "limitations": (
            "義務依銷售國家、產品分類、供應鏈角色及當地轉置法規而異；"
            "不可僅憑指令就推定微星所有市場與產品均承擔相同義務。"
        ),
        "quality": "Verified official regulation; country-specific obligations require review"
    },
    {
        "factor": "Legal",
        "topic": "歐盟REACH化學物質管理要求",
        "fact": (
            "歐盟REACH規則(EC) No 1907/2006規範化學物質的註冊、評估、授權與限制；"
            "若物品含有高度關注物質（SVHC）且濃度超過法定門檻，供應鏈可能負有資訊傳遞義務，"
            "並可能涉及通知或其他要求。"
        ),
        "published_or_updated": "2006-12-18公布；候選清單與附件限制持續更新",
        "source_name": "歐盟 EUR-Lex：Regulation (EC) No 1907/2006 (REACH)",
        "source_url": "https://eur-lex.europa.eu/eli/reg/2006/1907/oj",
        "relevance_to_msi": (
            "電子產品包含多種材料、零組件與化學物質，微星需向供應商取得材料資訊，"
            "並管理產品中受關注物質，以支援歐盟市場的供應鏈資訊與法規符合性。"
        ),
        "interpretation_type": "Chemical substance and supply-chain compliance",
        "limitations": (
            "SVHC候選清單會更新，是否觸發特定義務須檢視物品構成、濃度及最新清單；"
            "本筆不能證明任何微星產品含有超標物質。"
        ),
        "quality": "Verified official regulation; product composition not independently verified"
    }
]

existing_topics = {item.get("topic") for item in evidence}
added = 0
for item in new_items:
    if item["topic"] not in existing_topics:
        evidence.append(item)
        existing_topics.add(item["topic"])
        added += 1

data["generated_at"] = datetime.now().astimezone().isoformat(timespec="seconds")
path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")

counts = {}
for item in evidence:
    factor = item.get("factor", "Unknown")
    counts[factor] = counts.get(factor, 0) + 1

print(f"新增 Legal 法規證據：{added} 筆")
print(f"目前 PESTEL 證據：{len(evidence)} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    print(f"{factor}: {counts.get(factor, 0)} 筆")
print(f"更新檔案：{path}")
