import streamlit as st
from knowledge_base import KnowledgeBaseService
import requests
import json
import hmac
import hashlib
import base64
import time
import os

# ===================== 从环境变量读取钉钉机器人配置 =====================
DING_WEBHOOK = os.getenv("DING_WEBHOOK_URL", "")
DING_SIGN_SECRET = os.getenv("DING_SIGN_SECRET", "")
# ====================================================================

st.set_page_config(page_title="人事档案RAG问答", layout="wide")
st.title("人事档案知识库管理系统")

# 会话缓存初始化
if "chat_history" not in st.session_state:
    st.session_state.chat_history = []
if "latest_answer" not in st.session_state:
    st.session_state.latest_answer = []
if "show_clear_confirm" not in st.session_state:
    st.session_state.show_clear_confirm = False

# 侧边栏 文件上传模块
with st.sidebar:
    st.header("文件管理")
    st.subheader("上传人事TXT档案")
    uploaded_file = st.file_uploader("仅支持txt文件", type=["txt"])
    if uploaded_file:
        file_name = uploaded_file.name
        file_bytes = uploaded_file.read()
        try:
            file_text = file_bytes.decode("utf-8")
        except UnicodeDecodeError:
            file_text = file_bytes.decode("gbk")
        if st.button("确认批量上传") and file_text:
            with st.spinner("正在处理文档并向量化入库..."):
                res = KnowledgeBaseService.process_file(file_name, file_text)
                success = skip = fail = 0
                if res["status"] == "success":
                    success = 1
                    st.success(res["msg"])
                elif res["status"] == "skip":
                    skip = 1
                    st.info(res["msg"])
                else:
                    fail = 1
                    st.error(f"[Fail]{res['msg']}")
                st.write(f"批量处理完成：成功{success} | 跳过{skip} | 失败{fail}")
    
    st.divider()
    st.subheader("📚 已向量化文档")
    try:
        from vector_stores import get_document_list
        doc_list, doc_count = get_document_list()
        if doc_count == 0:
            st.info("暂无已向量化文档")
        else:
            st.success(f"共 {doc_count} 份文档")
            for idx, doc in enumerate(doc_list, 1):
                with st.expander(f"📄 {doc['filename']}", expanded=False):
                    st.write(f"**上传时间：** {doc['time']}")
                    st.write(f"**分块数量：** {doc['chunk_count']} 块")
    except Exception as e:
        st.error(f"加载文档列表失败：{str(e)}")

# 顶部操作按钮
col1, col2, col3 = st.columns([1, 1, 6])
with col1:
    if st.button("🔄 刷新页面"):
        st.rerun()
with col2:
    clear_btn = st.button("🗑️ 清空全部对话历史")
    if clear_btn:
        st.session_state.show_clear_confirm = True
    
    # 显示确认界面
    if st.session_state.show_clear_confirm:
        st.warning("⚠️ 操作不可逆：本地JSON对话文件、页面聊天全部清除！")
        confirm_check = st.checkbox("我已知晓风险，确认清空所有对话")
        if confirm_check:
            if st.button("执行清空", type="primary"):
                from file_history import get_history
                # 1. 清空持久化文件（双重兜底写入空数组）
                history_store = get_history("staff_chat_001")
                history_store.clear()
                # 2. 清空前端内存对话
                st.session_state.chat_history = []
                st.session_state.latest_answer = ""
                st.session_state.show_clear_confirm = False
                st.success("✅ 对话历史已全部清除，文件已置空！")
                # 直接刷新，无sleep阻塞
                st.rerun()
        if st.button("取消"):
            st.session_state.show_clear_confirm = False
            st.rerun()

st.divider()
st.header("智能问答")
st.info("上传人事档案后，在此提问员工相关信息；查询总人数、全部员工等统计问题会自动分批读取全库汇总，无遗漏")

# 渲染前端缓存的对话
for msg in st.session_state.chat_history:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])

# 判断统计类问题
def is_stat_question(text: str) -> bool:
    stat_keywords = ["多少个员工", "全部员工", "所有员工", "统计", "全部人员", "一共多少人", "列出所有人", "员工信息库一共有"]
    for kw in stat_keywords:
        if kw in text:
            return True
    return False

# 用户输入框
user_input = st.chat_input("请输入你的人事档案问题...")
if user_input:
    # 页面展示用户消息
    with st.chat_message("user"):
        st.markdown(user_input)
    st.session_state.chat_history.append({"role": "user", "content": user_input})

    # AI流式回复
    with st.chat_message("assistant"):
        response_placeholder = st.empty()
        full_answer = ""
        from rag import rag_chain, full_count_staff_chain

        if is_stat_question(user_input):
            full_answer = full_count_staff_chain()
            response_placeholder.markdown(full_answer)
        else:
            stream_generator = rag_chain.stream(
                {"input": user_input},
                config={"configurable": {"session_id": "staff_chat_001"}}
            )
            for chunk in stream_generator:
                full_answer += chunk
                response_placeholder.markdown(full_answer)

    st.session_state.chat_history.append({"role": "assistant", "content": full_answer})
    st.session_state.latest_answer = full_answer

# 钉钉发送函数
def send_dingtalk(question, answer):
    timestamp = str(round(time.time() * 1000))
    secret_enc = DING_SIGN_SECRET.encode("utf-8")
    string_to_sign = f"{timestamp}\n{DING_SIGN_SECRET}".encode("utf-8")
    hmac_code = hmac.new(secret_enc, string_to_sign, digestmod=hashlib.sha256).digest()
    sign = base64.b64encode(hmac_code).decode("utf-8")
    headers = {"Content-Type": "application/json"}
    push_content = f"【人事档案AI问答推送】\n用户提问：{question}\n\nAI回复：\n{answer}"
    req_data = {"msgtype": "text", "text": {"content": push_content}}
    params = {"timestamp": timestamp, "sign": sign}
    resp = requests.post(DING_WEBHOOK, params=params, data=json.dumps(req_data), headers=headers)
    return resp.json()

# 钉钉推送按钮
if st.session_state.latest_answer != "":
    st.divider()
    send_btn = st.button("📤 将本次问答发送至钉钉群")
    if send_btn:
        try:
            last_user_msg = None
            for msg in reversed(st.session_state.chat_history):
                if msg["role"] == "user":
                    last_user_msg = msg["content"]
                    break
            ding_res = send_dingtalk(last_user_msg, st.session_state.latest_answer)
            if ding_res.get("errcode") == 0:
                st.success("✅ 问答内容已成功发送到钉钉群！")
            else:
                st.error(f"❌ 发送失败，钉钉返回错误：{ding_res.get('errmsg')}")
        except Exception as e:
            st.error(f"❌ 请求异常，发送失败：{str(e)}")