"""
Company Analysis Agent - PESTEL Source Registry Builder

Creates a source registry and empty evidence structure for Taiwan's
computer hardware industry. It does not invent findings or impact ratings.
"""

import json
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUTPUT_DIR = ROOT / "data" / "processed"
OUTPUT_FILE = OUTPUT_DIR / "pestel_source_registry.json"

REGISTRY = {
    "project": "Company Analysis Agent",
    "target_company": {
        "name": "微星科技",
        "english_name": "Micro-Star International",
        "stock_code": "2377",
        "industry_scope": "Taiwan computer hardware, PC components and gaming systems"
    },
    "geographic_scope": "Taiwan",
    "created_at": None,
    "methodology": {
        "purpose": "Collect traceable evidence for PESTEL analysis.",
        "rules": [
            "Prefer official government and primary sources.",
            "Every finding must include at least one source URL and publication or retrieval date.",
            "Do not infer an opportunity or threat from a statistic without explaining the connection to the target industry.",
            "If evidence is unavailable, mark it Unavailable; do not guess.",
            "Separate verified facts from AI interpretation.",
            "A source registry entry is not itself evidence that a factor has a positive or negative impact."
        ],
        "impact_labels": ["Opportunity", "Threat", "Neutral", "Unclear"],
        "evidence_status_labels": ["Verified", "Calculated", "Estimated", "Unavailable", "Unverified"]
    },
    "factors": [
        {
            "id": "P",
            "name_en": "Political",
            "name_zh": "政治",
            "research_topics": [
                "Taiwan industrial and trade policy affecting electronics and computer hardware",
                "Government incentives for domestic manufacturing, R&D and supply-chain resilience",
                "Cross-strait and international trade-policy developments relevant to electronics supply chains"
            ],
            "industry_connection_questions": [
                "Could the policy change MSI's manufacturing, sourcing, investment or export conditions?",
                "Does the policy create subsidies, compliance costs or supply-chain opportunities?"
            ],
            "sources": [
                {
                    "source_id": "MOEA_POLICY",
                    "name": "Ministry of Economic Affairs - policy and annual plans",
                    "url": "https://www.moea.gov.tw/",
                    "source_type": "Government official publication",
                    "use": "Industrial policy, investment incentives and manufacturing policy"
                },
                {
                    "source_id": "NDC_POLICY",
                    "name": "National Development Council",
                    "url": "https://www.ndc.gov.tw/",
                    "source_type": "Government official publication",
                    "use": "National development, industrial transformation and supply-chain policy"
                }
            ]
        },
        {
            "id": "E",
            "name_en": "Economic",
            "name_zh": "經濟",
            "research_topics": [
                "GDP and business-cycle conditions",
                "Inflation and producer prices",
                "Interest rates and financing conditions",
                "NTD exchange rates and export-market conditions",
                "Industrial production and export orders"
            ],
            "industry_connection_questions": [
                "How could exchange-rate changes affect export revenue and imported component costs?",
                "Could inflation, interest rates or weaker demand affect PC and gaming-hardware spending?",
                "Do industrial production and export-order trends indicate changes in electronics demand?"
            ],
            "sources": [
                {
                    "source_id": "DGBAS_MACRO",
                    "name": "Directorate-General of Budget, Accounting and Statistics - macroeconomic statistics",
                    "url": "https://estatdb.dgbas.gov.tw/",
                    "source_type": "Government statistics database",
                    "use": "GDP, CPI and other national economic indicators"
                },
                {
                    "source_id": "CBC_API",
                    "name": "Central Bank of the Republic of China (Taiwan) - statistics API",
                    "url": "https://cpx.cbc.gov.tw/Data/ExportToEnAPIInfo",
                    "source_type": "Official statistical API documentation",
                    "use": "Exchange rates, interest rates and monetary/financial statistics"
                },
                {
                    "source_id": "MOEA_STATS",
                    "name": "Ministry of Economic Affairs - Department of Statistics",
                    "url": "https://www.moea.gov.tw/MNS/dos_e/home/Home.aspx",
                    "source_type": "Government statistics",
                    "use": "Industrial production, exports, export orders and manufacturing indicators"
                }
            ]
        },
        {
            "id": "S",
            "name_en": "Social",
            "name_zh": "社會",
            "research_topics": [
                "Workforce availability and technical talent supply",
                "Labor-force participation and demographic trends",
                "Consumer behavior related to PCs, gaming and digital devices",
                "Education and digital-skill development"
            ],
            "industry_connection_questions": [
                "Could technical labor availability affect recruitment and operating costs?",
                "Are demographic or consumer-behavior changes relevant to gaming PCs and computer components?"
            ],
            "sources": [
                {
                    "source_id": "DGBAS_LABOR",
                    "name": "DGBAS - Manpower Survey",
                    "url": "https://eng.dgbas.gov.tw/",
                    "source_type": "Government statistics and releases",
                    "use": "Employment, unemployment, labor-force participation and occupation data"
                },
                {
                    "source_id": "MOE_STATS",
                    "name": "Ministry of Education",
                    "url": "https://www.edu.tw/",
                    "source_type": "Government statistics and publications",
                    "use": "Education and talent-pipeline context"
                }
            ]
        },
        {
            "id": "T",
            "name_en": "Technological",
            "name_zh": "科技",
            "research_topics": [
                "AI PCs, GPUs, high-performance computing and edge-AI development",
                "Semiconductor and advanced-component technology trends",
                "R&D policy, industrial innovation and technology adoption",
                "Cybersecurity and product innovation"
            ],
            "industry_connection_questions": [
                "Could technology shifts change product demand, product lifecycles or competitive positioning?",
                "Does Taiwan's R&D and industrial-technology policy create opportunities or obligations for MSI?"
            ],
            "sources": [
                {
                    "source_id": "MOEA_DOIT",
                    "name": "MOEA - Department of Industrial Technology",
                    "url": "https://www.moea.gov.tw/MNS/doit_e/content/Content.aspx?menu_id=5437",
                    "source_type": "Government policy and R&D information",
                    "use": "Electronics, ICT, semiconductor and industrial R&D policy"
                },
                {
                    "source_id": "NSTC",
                    "name": "National Science and Technology Council",
                    "url": "https://www.nstc.gov.tw/",
                    "source_type": "Government policy and research information",
                    "use": "Science, technology, AI and R&D policy"
                }
            ]
        },
        {
            "id": "ECO",
            "name_en": "Environmental",
            "name_zh": "環境",
            "research_topics": [
                "Carbon fees and greenhouse-gas reporting requirements",
                "Electricity use and energy-efficiency requirements",
                "Waste electrical and electronic equipment and product lifecycle",
                "Supply-chain emissions and environmental disclosure"
            ],
            "industry_connection_questions": [
                "Could carbon fees or energy requirements affect manufacturing or supplier costs?",
                "Could product energy-efficiency, recycling or emissions disclosure requirements affect product design and supply-chain management?"
            ],
            "sources": [
                {
                    "source_id": "MOENV_LAWS",
                    "name": "Ministry of Environment - laws and regulations",
                    "url": "https://oaout.moenv.gov.tw/law/",
                    "source_type": "Official environmental regulations",
                    "use": "Climate policy, carbon fees and environmental compliance"
                },
                {
                    "source_id": "MOENV",
                    "name": "Ministry of Environment",
                    "url": "https://www.moenv.gov.tw/",
                    "source_type": "Government statistics and publications",
                    "use": "Greenhouse gases, environmental policy and environmental statistics"
                }
            ]
        },
        {
            "id": "L",
            "name_en": "Legal",
            "name_zh": "法律",
            "research_topics": [
                "Corporate, labor and occupational-safety requirements",
                "Environmental and product-compliance regulations",
                "Intellectual-property and cybersecurity requirements",
                "Export controls, sanctions and international trade compliance"
            ],
            "industry_connection_questions": [
                "Does a new law or regulation create additional compliance obligations for MSI or its suppliers?",
                "Could product safety, IP, cybersecurity or export-control rules affect product design or sales markets?"
            ],
            "sources": [
                {
                    "source_id": "MOJ_LAWS",
                    "name": "Ministry of Justice - Laws and Regulations Database",
                    "url": "https://law.moj.gov.tw/",
                    "source_type": "Official legal database",
                    "use": "Taiwan laws, regulations and amendments"
                },
                {
                    "source_id": "MOEA_TRADE",
                    "name": "Ministry of Economic Affairs",
                    "url": "https://www.moea.gov.tw/",
                    "source_type": "Government regulations and announcements",
                    "use": "Trade, export and industrial compliance announcements"
                }
            ]
        }
    ],
    "evidence": [],
    "analysis_status": "Sources registered; evidence collection and AI analysis not yet performed."
}


def main():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    REGISTRY["created_at"] = datetime.now(timezone.utc).isoformat(timespec="seconds")
    OUTPUT_FILE.write_text(
        json.dumps(REGISTRY, ensure_ascii=False, indent=2),
        encoding="utf-8"
    )
    source_count = sum(len(factor["sources"]) for factor in REGISTRY["factors"])
    print("=" * 60)
    print("Company Analysis Agent - PESTEL Source Registry")
    print("=" * 60)
    print(f"PESTEL 面向：{len(REGISTRY['factors'])}")
    print(f"登錄來源：{source_count}")
    print(f"證據紀錄：{len(REGISTRY['evidence'])}（尚未蒐集，不會虛構）")
    print(f"輸出位置：{OUTPUT_FILE}")
    print("=" * 60)


if __name__ == "__main__":
    main()
