import os
import json
from pathlib import Path
from langchain_core.chat_history import BaseChatMessageHistory
from langchain_core.messages import BaseMessage, messages_from_dict, messages_to_dict

# 统一指向runtime下的chat_history目录
CHAT_HISTORY_DIR = str(Path(__file__).resolve().parent.parent / "runtime" / "chat_history")
os.makedirs(CHAT_HISTORY_DIR, exist_ok=True)

class FileChatHistory(BaseChatMessageHistory):
    def __init__(self, session_id: str):
        self.session_id = session_id
        self.file_path = os.path.join(CHAT_HISTORY_DIR, f"{session_id}.json")
        self._load_messages()

    def _load_messages(self):
        self.messages = []
        if os.path.exists(self.file_path):
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    self.messages = messages_from_dict(data)
            except Exception:
                self.messages = []

    def _save_messages(self):
        try:
            data = messages_to_dict(self.messages)
            with open(self.file_path, "w", encoding="utf-8") as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print("保存对话异常:", e)

    def add_message(self, message: BaseMessage) -> None:
        self.messages.append(message)
        self._save_messages()

    def clear(self) -> None:
        # 彻底清空列表并强制写入空数组
        self.messages = []
        self._save_messages()
        # 额外兜底：直接写入空数组覆盖文件
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump([], f, ensure_ascii=False, indent=2)

def get_history(session_id: str) -> BaseChatMessageHistory:
    return FileChatHistory(session_id)