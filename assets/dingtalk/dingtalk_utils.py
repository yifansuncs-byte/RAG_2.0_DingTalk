import time
import hmac
import hashlib
import base64
import requests
from typing import Optional
import config_data as config
from safe_log import safe_info, safe_warning, safe_error

rate_limit_cache = {}

def webhook_sign(timestamp: int, secret: str) -> str:
    sign_str = f"{timestamp}\n{secret}"
    hmac_obj = hmac.new(secret.encode("utf-8"), sign_str.encode("utf-8"), hashlib.sha256)
    return base64.b64encode(hmac_obj.digest()).decode("utf-8")

def is_rate_limited(user_id: str) -> bool:
    now = time.time()
    last = rate_limit_cache.get(user_id, 0)
    if now - last < config.dingtalk_config["rate_limit_seconds"]:
        return True
    rate_limit_cache[user_id] = now
    return False

def split_long_text(content: str, max_len: int = 20000) -> list[str]:
    paragraphs = content.split("\n\n")
    res = []
    curr = ""
    for p in paragraphs:
        if len((curr + p).encode("utf-8")) + 30 < max_len:
            curr += p + "\n\n"
        else:
            if curr:
                res.append(curr.strip())
            curr = p + "\n\n"
    if curr:
        res.append(curr.strip())
    return res

def send_webhook_msg(content: str, msg_type: str = "text", retry=True) -> bool:
    webhook_url = config.dingtalk_config["webhook_url"].strip()
    webhook_secret = config.dingtalk_config["webhook_secret"].strip()
    # 空配置拦截
    if not webhook_url:
        safe_error("钉钉推送失败：未填写webhook地址")
        return False
    if not webhook_secret == "":
        safe_warning("钉钉警告：未配置加签密钥，机器人可能拦截消息")
    ts = str(round(time.time() * 1000))
    sign = webhook_sign(int(ts), webhook_secret)
    url = f"{webhook_url}&timestamp={ts}&sign={sign}"
    payload = {"msgtype": msg_type, msg_type: {"content": content}}
    try:
        resp = requests.post(url, json=payload, timeout=12)
        ret = resp.json()
        if ret.get("errcode") == 0:
            return True
        safe_error(f"钉钉推送返回错误：{ret}")
        if retry:
            time.sleep(1)
            return send_webhook_msg(content, msg_type, False)
        return False
    except Exception as e:
        safe_error(f"钉钉推送网络异常：{str(e)}")
        if retry:
            time.sleep(1)
            return send_webhook_msg(content, msg_type, False)
        return False

def send_long_msg(content: str) -> bool:
    max_text_len = config.dingtalk_config["max_message_length"]
    parts = split_long_text(content, max_text_len)
    succ_cnt = 0
    total = len(parts)
    for idx, text in enumerate(parts, 1):
        wrap = f"【分段{idx}/{total}】\n{text}"
        if send_webhook_msg(wrap):
            succ_cnt += 1
        time.sleep(0.4)
    safe_info(f"钉钉长消息发送：成功{succ_cnt}/{total}")
    return succ_cnt == total

def send_mention_msg(content: str, at_user_ids: list[str]) -> bool:
    webhook_url = config.dingtalk_config["webhook_url"].strip()
    webhook_secret = config.dingtalk_config["webhook_secret"].strip()
    if not webhook_url:
        safe_error("@推送失败：无webhook地址")
        return False
    ts = str(round(time.time() * 1000))
    sign = webhook_sign(int(ts), webhook_secret)
    url = f"{webhook_url}&timestamp={ts}&sign={sign}"
    payload = {
        "msgtype": "text",
        "text": {"content": content},
        "at": {
            "atUserIds": at_user_ids,
            "isAtAll": False
        }
    }
    try:
        resp = requests.post(url, json=payload, timeout=12)
        ret = resp.json()
        if ret.get("errcode") == 0:
            return True
        safe_error(f"@消息推送失败：{ret}")
        return False
    except Exception as e:
        safe_error(f"@推送网络异常：{str(e)}")
        return False