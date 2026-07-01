"""
安全日志工具：全局捕获 I/O operation on closed file 异常，统一UTF8编码，无英文报错
"""
import logging
import sys
from pathlib import Path

LOG_FILE = Path(__file__).resolve().parent / "run_log.txt"

class _SafeStreamHandler(logging.Handler):
    def emit(self, record):
        try:
            msg = self.format(record)
            stream = sys.stdout
            if not stream.closed:
                stream.write(msg + "\n")
                stream.flush()
        except (ValueError, AttributeError, OSError):
            pass

class _SafeFileHandler(logging.Handler):
    def emit(self, record):
        try:
            msg = self.format(record)
            with open(LOG_FILE, "a", encoding="utf-8") as f:
                f.write(msg + "\n")
        except Exception:
            pass

_safe_formatter = logging.Formatter(
    "%(asctime)s [%(levelname)s] %(message)s",
    datefmt="%Y-%m-%d %H:%M:%S"
)

# 控制台输出
stream_handler = _SafeStreamHandler()
stream_handler.setFormatter(_safe_formatter)
# 文件日志
file_handler = _SafeFileHandler()
file_handler.setFormatter(_safe_formatter)

_safe_logger = logging.getLogger("rag_safe_log")
_safe_logger.setLevel(logging.INFO)
_safe_logger.addHandler(stream_handler)
_safe_logger.addHandler(file_handler)
_safe_logger.propagate = False

# 对外统一接口
def safe_info(msg, *args):
    _safe_logger.info(msg, *args)

def safe_warning(msg, *args):
    _safe_logger.warning(msg, *args)

def safe_error(msg, *args):
    _safe_logger.error(msg, *args)

def safe_debug(msg, *args):
    _safe_logger.debug(msg, *args)