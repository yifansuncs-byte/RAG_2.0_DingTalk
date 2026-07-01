from fastapi import FastAPI, Request
import requests
import json
import time
import hmac
import hashlib
import base64
import os
from rag import rag_chain
from config_data import session_config

app = FastAPI(title="人事RAG钉钉对接服务")

# ========== 从环境变量读取钉钉机器人信息 ==========
DING_WEBHOOK = os.getenv("DING_WEBHOOK_URL", "")
DING_SIGN_SECRET = os.getenv("DING_SIGN_SECRET", "")

if not DING_WEBHOOK or not DING_SIGN_SECRET:
    raise ValueError("未配置钉钉机器人信息，请在环境变量中设置 DING_WEBHOOK_URL 和 DING_SIGN_SECRET")

# 钉钉机器人签名校验函数
def verify_ding_sign(timestamp: str, sign: str) -> bool:
    secret_enc = DING_SIGN_SECRET.encode("utf-8")
    string_to_sign = f"{timestamp}\n{DING_SIGN_SECRET}".encode("utf-8")
    hmac_code = hmac.new(secret_enc, string_to_sign, digestmod=hashlib.sha256).digest()
    sign2 = base64.b64encode(hmac_code).decode("utf-8")
    return sign2 == sign


# 发送文本消息到钉钉群
def send_ding_msg(content: str):
    headers = {"Content-Type": "application/json"}
    data = {
        "msgtype": "text",
        "text": {"content": content}
    }
    resp = requests.post(DING_WEBHOOK, headers=headers, data=json.dumps(data))
    return resp.json()


# 钉钉消息回调接口
@app.post("/dingtalk/chat")
async def dingtalk_callback(request: Request):
    headers = request.headers
    timestamp = headers.get("x-ding-timestamp", "")
    sign = headers.get("x-ding-sign", "")

    # 签名校验，非法请求直接拦截
    if not timestamp or not sign or not verify_ding_sign(timestamp, sign):
        return {"code": 403, "msg": "非法请求，签名校验失败"}

    data = await request.json()
    # 提取用户提问文本
    user_text = data.get("text", {}).get("content", "").strip()
    if not user_text:
        send_ding_msg("未识别到你的提问，请重新发送人事相关问题！")
        return {"code": 0, "msg": "无有效提问内容"}

    # 调用本地已调试好的RAG问答链，复用网页端知识库逻辑
    try:
        answer = rag_chain.invoke(
            {"input": user_text},
            config=session_config
        )
        reply_text = f"【人事档案AI助手】\n问题：{user_text}\n\n回答：\n{answer}"
    except Exception as e:
        reply_text = f"AI查询失败，请稍后重试，错误信息：{str(e)}"

    # 将回答推送回钉钉群
    send_ding_msg(reply_text)
    return {"code": 0, "question": user_text, "answer": reply_text}


if __name__ == "__main__":
    import uvicorn

    # 0.0.0.0 局域网可访问，端口8000
    uvicorn.run("dingtalk_server:app", host="0.0.0.0", port=8000, reload=True)