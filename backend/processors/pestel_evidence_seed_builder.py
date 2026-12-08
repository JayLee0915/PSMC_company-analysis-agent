import json
from pathlib import Path
from datetime import datetime

OUTPUT = Path("data/processed/pestel_evidence_seed.json")
OUTPUT.parent.mkdir(parents=True, exist_ok=True)

report = {
    "project": "MSI Company Analysis Agent",
    "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
    "scope": {
        "company": "微星科技（2377）",
        "period": "以2021–2025為主要分析期間；法規與政策另記公告／生效日期",
        "note": "本檔是第一批可追溯的 PESTEL 證據種子資料，不代表六個面向已全部完成。"
    },
    "evidence": [
        {
            "factor": "Political",
            "topic": "台灣戰略性高科技貨品出口管制",
            "fact": "經濟部《戰略性高科技貨品輸出入管理辦法》規範戰略性高科技貨品輸出入；符合規範的貨品出口前須向主管機關申請輸出許可。",
            "published_or_updated": "2023-10-31",
            "source_name": "經濟部主管法規共用系統",
            "source_url": "https://law.moea.gov.tw/EngLawContent.aspx?id=10596",
            "relevance_to_msi": "微星產品涉及電腦、顯示卡及高效能運算相關硬體；若特定產品或交易落入管制清單，可能增加出口審查、文件及交貨安排成本。",
            "interpretation_type": "Potential risk",
            "limitations": "不能據此推定微星所有產品均受管制；需逐項核對管制清單、規格、目的地與交易對象。",
            "quality": "Verified source; company impact requires product-level verification"
        },
        {
            "factor": "Social",
            "topic": "台灣電競消費與硬體支出",
            "fact": "教育部體育署調查資料顯示，電競消費支出由108年的7.4205億元，增加至112年的9.8804億元；112年硬體設備支出約6.3386億元，為各電競消費項目最高。",
            "published_or_updated": "112年度調查報告（報告頁面標示電競消費支出趨勢）",
            "source_name": "教育部體育署《我國民眾運動消費支出調查報告》",
            "source_url": "https://www.sa.gov.tw/Resource/1/1/1/8747/112%E5%B9%B4%E5%BA%A6%E6%88%91%E5%9C%8B%E6%B0%91%E7%9C%BE%E9%81%8B%E5%8B%95%E6%B6%88%E8%B2%BB%E6%94%AF%E5%87%BA%E8%AA%BF%E6%9F%A5%E5%A0%B1%E5%91%8A-FINAL.pdf",
            "relevance_to_msi": "電競硬體消費是微星電競筆電、桌機、顯示卡及周邊產品的潛在需求背景。",
            "interpretation_type": "Market demand context",
            "limitations": "電競硬體支出不等於微星營收或市占率；調查年度與本專案財務年度需清楚標示。",
            "quality": "Verified source; not company-specific"
        },
        {
            "factor": "Social",
            "topic": "台灣玩家使用平台概況",
            "fact": "僑務委員會轉述 MIC 以2024年資料進行的調查：台灣網路使用者中，26%使用個人電腦玩遊戲；手機遊戲仍是最普遍的平台。",
            "published_or_updated": "2025-11-15",
            "source_name": "僑務委員會轉述 MIC 調查",
            "source_url": "https://www.ocac.gov.tw/OCAC/Eng/Pages/Detail.aspx?nodeid=329&pid=81271612",
            "relevance_to_msi": "顯示 PC 遊戲是遊戲市場的一部分，但不是唯一或最大平台；可用來避免高估電競 PC 的整體消費需求。",
            "interpretation_type": "Market demand context",
            "limitations": "屬網路使用者平台使用比例，不是 PC 硬體購買率，也不能直接推算微星需求。",
            "quality": "Secondary report of MIC survey"
        },
        {
            "factor": "Technological",
            "topic": "AI與半導體產業發展",
            "fact": "經濟部資料指出，2025年台灣半導體產值約6.8384兆元，AI產業產值約2.1203兆元；政府並持續推動先進封裝、矽光子及AI產業應用。",
            "published_or_updated": "2026年度政策／產業資料（涵蓋2025年）",
            "source_name": "經濟部五大信賴產業資料",
            "source_url": "https://www.moea.gov.tw/MNS/populace/content/wHandMenuFile.ashx?file_id=38766",
            "relevance_to_msi": "AI運算需求可能帶動GPU、電腦硬體及相關系統需求，也提高產品規格、散熱、電源與研發競爭要求。",
            "interpretation_type": "Technology opportunity and competitive pressure",
            "limitations": "半導體與AI產值不是微星可取得的市場規模；微星受益程度仍需以公司產品組合、營收與出貨資料驗證。",
            "quality": "Verified source; company impact is analytical inference"
        },
        {
            "factor": "Technological",
            "topic": "AI伺服器與資訊電子產業成長",
            "fact": "經濟部指出，113年電腦電子產品及光學製品業營收年增34.1%，並提及AI伺服器出貨增加是重要成長動能。",
            "published_or_updated": "2026-06-05（統計涵蓋民國113年）",
            "source_name": "經濟部統計處：我國資訊電子產業營運及群聚分布概況",
            "source_url": "https://www.moea.gov.tw/MNS/populace/news/wHandNews_File.ashx?file_id=125695",
            "relevance_to_msi": "反映台灣資訊電子供應鏈的技術與需求重心向AI伺服器及高效能運算移動；可作為產業技術環境背景。",
            "interpretation_type": "Industry technology trend",
            "limitations": "此產業分類涵蓋多種產品與廠商，不可直接視為微星伺服器營收或成長率。",
            "quality": "Verified source; industry-level"
        },
        {
            "factor": "Environmental",
            "topic": "台灣碳費制度",
            "fact": "台灣碳費一般費率為每公噸二氧化碳當量新台幣300元；優惠費率依減量計畫及適用條件為每公噸50元或100元，制度自2025-01-01起生效。",
            "published_or_updated": "2024-10-21公告；2025-01-01生效",
            "source_name": "環境部碳費徵收費率公告",
            "source_url": "https://oaout.moenv.gov.tw/law/EngLawContent.aspx?id=340&lan=E&media=print",
            "relevance_to_msi": "若微星自有或供應鏈相關廠區屬法定徵收對象，碳排與用電管理可能影響營運成本；也可能增加供應鏈碳資料管理要求。",
            "interpretation_type": "Potential cost and transition pressure",
            "limitations": "碳費並非對所有企業一律徵收；須確認排放門檻、列管對象及微星實際廠區／供應鏈暴露。",
            "quality": "Verified regulation; applicability to MSI not yet verified"
        },
        {
            "factor": "Legal",
            "topic": "戰略性高科技貨品輸出許可",
            "fact": "經濟部規定，輸出戰略性高科技貨品前，出口人須向國際貿易署或指定機關申請輸出許可；許可一般有效六個月，特定條件下可延長。",
            "published_or_updated": "2023-10-31",
            "source_name": "經濟部《戰略性高科技貨品輸出入管理辦法》",
            "source_url": "https://law.moea.gov.tw/EngLawContent.aspx?id=10596",
            "relevance_to_msi": "若產品規格、目的地或交易對象涉及管制，可能影響出口程序、交期與合規成本。",
            "interpretation_type": "Compliance requirement",
            "limitations": "須按產品技術規格與交易情境判定，不可直接認定微星一般消費性產品都需要許可。",
            "quality": "Verified regulation; applicability requires item-level review"
        },
        {
            "factor": "Legal",
            "topic": "碳費徵收法規與適用門檻",
            "fact": "環境部法規規定，碳費適用於依法須盤查、登錄及查驗，且全廠（場）直接排放與用電間接排放合計達法定門檻的排放源；法規門檻為年排放量超過25,000公噸二氧化碳當量。",
            "published_or_updated": "2024-08-29公布；2026-09-01修正",
            "source_name": "環境部《碳費收費辦法》",
            "source_url": "https://oaout.moenv.gov.tw/law/EngLawContent.aspx?id=371&lan=E",
            "relevance_to_msi": "提供判斷微星台灣廠區是否可能負有碳費申報與繳納義務的法律依據。",
            "interpretation_type": "Legal compliance threshold",
            "limitations": "仍需取得微星各適用排放源的盤查數據與列管狀態，才能判定實際義務。",
            "quality": "Verified regulation; company applicability not yet verified"
        }
    ],
    "not_yet_covered": [
        "Political：美中科技管制及主要市場貿易政策的年度變化與對微星產品的具體影響",
        "Social：人口、消費能力、PC換機週期與人才供給等補充指標",
        "Technological：GPU世代、AI PC、產品研發與競爭技術的公司層級證據",
        "Environmental：微星自身溫室氣體盤查、能源使用、廢棄物與供應鏈減碳資料",
        "Legal：歐盟產品環保／資安／產品安全規範，以及微星實際適用情形"
    ],
    "methodology": {
        "rule": "每筆證據分開記錄來源事實、對微星的關聯、分析推論及限制；不得把產業統計寫成微星公司數據。",
        "quality_labels": ["Verified", "Calculated", "Estimated", "Unavailable", "Unverified"]
    }
}

OUTPUT.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(f"已建立：{OUTPUT}")
print(f"PESTEL 證據：{len(report['evidence'])} 筆")
for factor in ["Political", "Social", "Technological", "Environmental", "Legal"]:
    count = sum(1 for item in report["evidence"] if item["factor"] == factor)
    print(f"{factor}: {count} 筆")
print("注意：這是第一批來源證據，仍需補齊各面向的公司層級關聯與缺口。")
