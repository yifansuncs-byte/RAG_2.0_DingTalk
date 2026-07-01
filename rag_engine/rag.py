from langchain_core.runnables import RunnablePassthrough, RunnableWithMessageHistory
from langchain_core.prompts import ChatPromptTemplate, MessagesPlaceholder
from langchain_core.output_parsers import StrOutputParser
from vector_stores import get_retriever, get_all_documents_page
from file_history import get_history
from config_data import ARK_API_KEY, LLM_MODEL_NAME, llm_model

# -------------------------- 常规问答Prompt --------------------------
prompt = ChatPromptTemplate.from_messages([
    ("system", "你是人事档案助手，仅根据下方知识库内容回答用户问题，无相关内容直接告知无匹配资料。知识库上下文：{context}"),
    MessagesPlaceholder(variable_name="history"),
    ("user", "{input}")
])

# -------------------------- 分批提取人名专用Prompt --------------------------
extract_name_prompt = ChatPromptTemplate.from_messages([
    ("system", "仅提取本段文本内所有员工姓名，只输出逗号分隔的人名，不要多余文字、不要解释、不要数字；本段无员工则直接输出空字符串。待提取文本：{chunk_text}")
])

# -------------------------- 最终汇总统计Prompt --------------------------
count_all_prompt = ChatPromptTemplate.from_messages([
    ("system", "下面是全部提取到的不重复员工姓名列表，先去重，再统计总人数，完整分行列出所有人员，格式清晰。全部姓名列表：{name_list}"),
    ("user", "统计总共有多少员工，完整列出全部名单")
])

# 普通检索器
retriever = get_retriever()

# 普通文档格式化函数
def format_docs(docs):
    if not docs:
        return "暂无匹配档案资料"
    return "\n\n".join([doc["page_content"] if isinstance(doc, dict) else doc.page_content for doc in docs])

# 常规流式问答链路（日常查询单人信息使用）
base_chain = (
    {
        "input": RunnablePassthrough(),
        "context": lambda x: format_docs(retriever.invoke(x["input"])),
        "history": lambda x: x["history"]
    }
    | prompt
    | llm_model
    | StrOutputParser()
)

# 带多轮对话记忆的主问答链
rag_chain = RunnableWithMessageHistory(
    runnable=base_chain,
    get_session_history=get_history,
    input_messages_key="input",
    history_messages_key="history"
)

# 分段提取人名子链
extract_chain = extract_name_prompt | llm_model | StrOutputParser()
# 汇总计数子链
count_chain = count_all_prompt | llm_model | StrOutputParser()

# ===================== 全局分批统计总函数（解决长文本截断漏人） =====================
def full_count_staff_chain():
    # 分页读取全部向量文档
    all_docs, total_store = get_all_documents_page(page_size=50)
    all_unique_names = set()

    # 每30个文档为一段送入模型提取姓名，控制单段文本长度
    for i in range(0, len(all_docs), 30):
        chunk_batch = all_docs[i:i+30]
        chunk_text = "\n=====文档分割=====\n".join([d["page_content"] for d in chunk_batch])
        # 调用模型提取本段所有人名
        raw_names = extract_chain.invoke({"chunk_text": chunk_text})
        name_arr = [name.strip() for name in raw_names.split("，") if name.strip()]
        for name in name_arr:
            all_unique_names.add(name)

    # 合并全部唯一姓名交给模型汇总输出
    all_name_text = "、".join(list(all_unique_names))
    final_result = count_chain.invoke({"name_list": all_name_text})
    return final_result