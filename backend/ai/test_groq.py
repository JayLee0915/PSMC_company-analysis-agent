
import os
from pathlib import Path

from dotenv import load_dotenv
from groq import Groq

# 找到專案根目錄
PROJECT_ROOT = Path(__file__).resolve().parents[2]

# 載入 .env
load_dotenv(PROJECT_ROOT / ".env")

# 讀取 API Key
api_key = os.getenv("GROQ_API_KEY")

if not api_key:
    raise ValueError(
        "找不到 GROQ_API_KEY，請檢查專案根目錄的 .env"
    )

# 建立 Groq Client
client = Groq(api_key=api_key)

# 使用 Groq 官方建議的替代模型
MODEL_NAME = "openai/gpt-oss-120b"

try:
    print("正在連接 Groq API...")
    print(f"使用模型：{MODEL_NAME}")

    response = client.chat.completions.create(
        model=MODEL_NAME,
        messages=[
            {
                "role": "system",
                "content": "你是一位專業的財務分析助理，請使用繁體中文回答。"
            },
            {
                "role": "user",
                "content": "請簡短介紹什麼是財務分析，以及它對企業管理有什麼幫助。"
            }
        ],
        temperature=0.3,
        max_completion_tokens=500
    )

    print("\nGroq API 呼叫成功！")
    print("=" * 50)
    print(response.choices[0].message.content)
    print("=" * 50)

    print("\nToken 使用量：")
    print(response.usage)

except Exception as error:
    print("\nGroq API 呼叫失敗：")
    print(type(error).__name__)
    print(error)
