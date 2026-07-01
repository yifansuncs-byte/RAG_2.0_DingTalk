import os
from pathlib import Path

# 全局变量提前声明，解决外部导入失败
ARK_API_KEY = ""
LLM_MODEL_NAME = ""

# 读取运行模式
项目根目录 = Path(__file__).resolve().parent.parent  # 回到项目根目录（rag_engine的上一级）
模式文件 = 项目根目录 / "data" / "run_mode.txt"
数据目录 = 项目根目录 / "data"
运行时目录 = 项目根目录 / "runtime"

if 模式文件.exists():
    运行模式 = 模式文件.read_text(encoding="utf-8").strip()
else:
    运行模式 = "api"  # 默认API模式

if 运行模式 == "ollama":
    # ========== 本地Ollama模式配置 ==========
    from langchain_community.llms import Ollama
    from langchain_community.embeddings import OllamaEmbeddings

    # Ollama配置（默认使用localhost:11434）
    OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
    OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "qwen2.5-coder:3b")  # 对话模型
    EMBED_MODEL = "bge-m3:latest"  # 向量模型固定bge-m3

    print(f"🦙 使用本地Ollama模式")
    print(f"🔤 对话模型: {OLLAMA_MODEL}")
    print(f"🔍 向量模型: {EMBED_MODEL}")
    print(f"📍 地址: {OLLAMA_BASE_URL}")

    # 对话 LLM
    llm_model = Ollama(
        model=OLLAMA_MODEL,
        base_url=OLLAMA_BASE_URL,
        temperature=1,
        num_ctx=8192
    )
    deepseek_model = llm_model

    # 向量嵌入模型 → 强制使用 bge-m3:latest
    embedding_model = OllamaEmbeddings(
        model=EMBED_MODEL,
        base_url=OLLAMA_BASE_URL
    )

else:
    # ========== 云端API模式（豆包大模型）配置 ==========
    from langchain_openai import ChatOpenAI
    from langchain_community.embeddings import DashScopeEmbeddings

    # 读取系统环境变量，赋值给全局变量
    ARK_API_KEY = os.getenv("DOUBAO_API_KEY")
    LLM_MODEL_NAME = "doubao-seed-2-0-mini-260428"

    if not ARK_API_KEY:
        raise ValueError("未读取到系统环境变量【DOUBAO_API_KEY】，请配置后重启终端/IDE！")

    print(f"☁️ 使用云端API模式 | 模型: {LLM_MODEL_NAME}")

    llm_model = ChatOpenAI(
        model=LLM_MODEL_NAME,
        api_key=ARK_API_KEY,
        base_url="https://ark.cn-beijing.volces.com/api/v3",
        streaming=True,
        temperature=0.001,
        max_tokens=4096
    )
    deepseek_model = llm_model

    EMBEDDING_MODEL = "text-embedding-v3"
    embedding_model = DashScopeEmbeddings(model=EMBEDDING_MODEL)

# ===================== 全局公共配置（可全文件导入） =====================
collection_name = 'RAG'
if 运行模式 == "ollama":
    persist_directory = str(运行时目录 / 'Chroma_db_ollama')
    md5_path = str(数据目录 / 'md5_ollama.txt')
else:
    persist_directory = str(运行时目录 / 'Chroma_db')
    md5_path = str(数据目录 / 'md5.txt')

chunk_size = 2000
chunk_overlap = 200
separator = ["\n\n", "\n", "====="]  # 按员工档案分隔符切分
max_split_length = 2000

similarity_threshold = 3
EMBED_BATCH_MAX = 10
CLEAN_TEXT_REG = r'[\x00-\x08\x0b\x0c\x0e-\x1f]'

session_config = {
    "configurable": {
        "session_id": "staff_chat_001"
    }
}