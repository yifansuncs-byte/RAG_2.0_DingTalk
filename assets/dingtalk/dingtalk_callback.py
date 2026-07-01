import sys
import io

try:
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
except (ValueError, AttributeError, OSError):
    pass
try:
    sys.stderr = io.TextIOWrapper(sys.stderr.buffer, encoding="utf-8", errors="replace")
except (ValueError, AttributeError, OSError):
    pass

import json
import time
import re
import logging
from flask import Flask, request, jsonify
import config_data as config
from rag import RAGService
from dingtalk.dingtalk_utils import is_rate_limited, send_mention_message, send_long_message

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s [钉钉] %(levelname)s: %(message)s',
    datefmt='%Y-%m-%d %H:%M:%S',
    handlers=[logging.StreamHandler()]
)
logger = logging.getLogger(__name__)
app = Flask(__name__)

try:
    rag_service = RAGService()
except Exception as e:
    logger.error(f"[错误] RAG 服务初始化失败：{type(e).__name__} - {e}")
    print(f"[错误] 钉钉回调服务启动失败，无法初始化 RAG 服务，原因：{type(e).__name__}")
    rag_service = None


def clean_markdown_for_dingtalk(text):
    """清理 Markdown 格式，转为纯文本"""
    text = text.replace('**', '').replace('__', '')
    text = text.replace('*', '')
    text = re.sub(r'^#+\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'\[(.*?)\]\(.*?\)', r'\1', text)
    text = re.sub(r'^-+\s+', '', text, flags=re.MULTILINE)
    text = re.sub(r'^\d+\.\s+', '', text, flags=re.MULTILINE)
    text = text.replace('`', '').replace('~~', '')
    return text.strip()


@app.route('/dingtalk/callback', methods=['POST'])
def callback():
    try:
        data = request.get_json()
        event_type = data.get('EventType', '')
        logger.info(f'收到事件类型：{event_type}')
        if event_type == 'check_url':
            return jsonify({'errcode': 0, 'errmsg': 'ok'})
        elif event_type == 'chat_openai_group_msg':
            return handle_group_message(data)
        else:
            return jsonify({'errcode': 0, 'errmsg': 'ok'})
    except Exception as e:
        logger.error(f'[错误] 回调处理异常：{type(e).__name__} - {e}')
        return jsonify({'errcode': 500, 'errmsg': '内部错误'})


def handle_group_message(data):
    try:
        sender_id = data.get('senderStaffId', '')
        sender_name = data.get('senderNick', '')
        text_content = ''
        content = data.get('text', {})
        if isinstance(content, dict):
            text_content = content.get('content', '')
        elif isinstance(content, str):
            text_content = content
        if not text_content:
            return {'errcode': 0, 'errmsg': 'ok'}
        if '@' not in text_content:
            return {'errcode': 0, 'errmsg': 'ok'}
        if is_rate_limited(sender_id):
            send_mention_message(
                '@' + sender_name + ' 提问过于频繁，请稍后再试',
                [sender_id]
            )
            return {'errcode': 0, 'errmsg': 'ok'}
        if rag_service is None:
            send_mention_message(
                '@' + sender_name + ' 知识库服务未就绪，请稍后重试',
                [sender_id]
            )
            return {'errcode': 0, 'errmsg': 'ok'}
        session_id = 'dingtalk_' + str(sender_id)
        logger.info(f'RAG 查询：会话={session_id}，查询内容={text_content}')
        try:
            result = rag_service.chain.invoke(
                {'input': text_content},
                config={'configurable': {'session_id': session_id}}
            )
            cleaned_result = clean_markdown_for_dingtalk(result)
            if not cleaned_result:
                send_mention_message(
                    '@' + sender_name + ' 暂无相关资料或查询失败',
                    [sender_id]
                )
            else:
                reply = '@' + sender_name + ' RAG 查询结果：\n\n' + cleaned_result
                success = send_long_message(reply)
                if success:
                    logger.info(f'回复成功：{sender_id}')
                else:
                    logger.error(f'回复失败：{sender_id}')
        except Exception as e:
            logger.error(f'[错误] RAG 查询失败：{type(e).__name__} - {e}')
            send_mention_message(
                '@' + sender_name + ' 查询异常，请稍后重试',
                [sender_id]
            )
    except Exception as e:
        logger.error(f'[错误] 群消息处理异常：{type(e).__name__} - {e}')
    return {'errcode': 0, 'errmsg': 'ok'}


@app.route('/health', methods=['GET'])
def health_check():
    return jsonify({'status': 'ok'})


if __name__ == '__main__':
    port = config.dingtalk_config['callback_port']
    logger.info(f'钉钉回调服务已启动，端口：{port}')
    try:
        app.run(host='0.0.0.0', port=port, debug=False)
    except Exception as e:
        logger.error(f'[错误] 启动失败：{type(e).__name__} - {e}')
        print(f'[错误] 钉钉回调服务启动失败，原因：{type(e).__name__}')
