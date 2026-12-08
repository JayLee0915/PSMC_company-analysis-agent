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
        "factor": "Technological",
        "topic": "微星研發投入與AI技術研發方向",
        "fact": (
            "微星2025年合併財務報表列示研究發展費用為新台幣5,219,959仟元，"
            "2024年為5,139,124仟元，增加約1.57%。微星2025年營業報告指出，"
            "未來研發將持續投入AI應用、雲端運算及綠色設計，並強化AI軟硬體整合。"
        ),
        "published_or_updated": "2025年度財報及2025年營業報告",
        "source_name": "微星科技2025年度合併財務報告及2026年股東會議事手冊",
        "source_url": "https://storage-asset.msi.com/file/pdf/investor/financial/114Q4_AIA.pdf",
        "additional_sources": [
            "https://storage-asset.msi.com/file/pdf/investor/book/2026-Handbook.pdf"
        ],
        "relevance_to_msi": (
            "研發投入是微星維持主機板、顯示卡、電競產品及AI相關產品競爭力的重要資源。"
            "AI、雲端運算與軟硬體整合也顯示公司正將研發方向延伸至新興運算需求。"
        ),
        "interpretation_type": "Company R&D investment and technology strategy",
        "limitations": (
            "研發費用增加不必然代表研發效率或技術成果同步提高；"
            "營業報告中的研發方向屬公司策略揭露，不等於已實現的營收或市占率。"
        ),
        "quality": "Official company financial and business disclosures"
    },
    {
        "factor": "Technological",
        "topic": "微星AI伺服器產品與資料中心市場布局",
        "fact": (
            "微星於2025年公開展示採用NVIDIA MGX及DGX參考架構的AI解決方案，"
            "並於2025年8月公布搭載NVIDIA RTX PRO 6000 Blackwell Server Edition GPU的"
            "4U CG480-S5063與2U CG290-S3063 AI伺服器產品。"
        ),
        "published_or_updated": "2025-05-19、2025-08-26",
        "source_name": "微星官方產品新聞",
        "source_url": "https://www.msi.com/news/detail/MSI-Unveils-Next-Level-AI-Solutions-Using--NVIDIA-MGX-and-DGX-Station-at-COMPUTEX-2025-146296",
        "additional_sources": [
            "https://www.msi.com/news/detail/MSI-Expands-NVIDIA-RTX-PRO-Server-Lineup---Accelerated-by-RTX-PRO-6000-Blackwell-Server-Edition-GPU-146930"
        ],
        "relevance_to_msi": (
            "顯示微星正將既有主機板、顯示卡及系統整合能力延伸至企業級AI伺服器與資料中心市場，"
            "有機會擴大產品組合，但也需要面對伺服器品牌、系統整合商及大型供應商競爭。"
        ),
        "interpretation_type": "Company product development and market positioning",
        "limitations": (
            "產品發布證明公司具備相關產品布局，不代表已取得特定訂單、出貨規模、"
            "獲利能力或市場份額；這些仍需財報或營運資料驗證。"
        ),
        "quality": "Official company product announcements"
    },
    {
        "factor": "Technological",
        "topic": "微星AI PC與終端裝置AI整合",
        "fact": (
            "微星2025年營業報告表示公司積極拓展AI PC領域；"
            "官方AI產品頁面介紹搭載Intel Core Ultra處理器與NVIDIA GeForce RTX 50系列顯示卡的AI PC，"
            "並提供AI Engine等軟體功能。"
        ),
        "published_or_updated": "2025年度營業報告；官方產品頁面現行資訊",
        "source_name": "微星2025年營業報告及官方AI產品介紹",
        "source_url": "https://tw.msi.com/Landing/Artificial-Intelligence",
        "additional_sources": [
            "https://storage-asset.msi.com/file/pdf/investor/book/2026-Handbook.pdf"
        ],
        "relevance_to_msi": (
            "AI PC讓微星能把AI運算能力整合進電競、創作者及商務電腦產品，"
            "有助於產品差異化，也使公司必須持續跟進CPU、GPU、NPU與本地端AI軟體生態。"
        ),
        "interpretation_type": "Company product strategy",
        "limitations": (
            "官方產品介紹只能證明產品功能與布局，不能直接證明消費者採用率、"
            "AI PC銷售占比或對公司獲利的實際貢獻。"
        ),
        "quality": "Official company disclosure and product information"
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

print(f"新增 Technological 公司層級證據：{added} 筆")
print(f"目前 PESTEL 證據：{len(evidence)} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    print(f"{factor}: {counts.get(factor, 0)} 筆")
print(f"更新檔案：{path}")
