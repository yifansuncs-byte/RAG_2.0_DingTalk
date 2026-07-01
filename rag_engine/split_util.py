import config_data as config
from safe_log import safe_info, safe_warning, safe_error
from langchain_text_splitters import RecursiveCharacterTextSplitter
from typing import List, Tuple


def split_normal_text(text: str) -> List[str]:
    if not text or not text.strip():
        safe_warning("split_normal_text收到空文本，跳过分割")
        return []

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=config.chunk_size,
        chunk_overlap=config.chunk_overlap,
        length_function=len,
        separators=config.separator,
    )
    chunks = splitter.split_text(text)

    chunks = [c for c in chunks if len(c.strip()) >= 10]

    if not chunks:
        safe_warning("split_normal_text分割后无有效文本块")
        return []

    safe_info(f"通用文本分割完成：{len(chunks)}块")
    return chunks


def split_employee_archive(text: str) -> List[str]:
    if not text or not text.strip():
        safe_warning("split_employee_archive收到空文本，跳过分割")
        return []

    separator = config.EMPLOYEE_SEPARATOR
    if separator in text:
        archives = [b.strip() for b in text.split(separator) if b.strip()]
        if not archives:
            safe_warning("分割后无有效员工档案数据")
            return []

        for idx, arc in enumerate(archives):
            safe_info(f"档案{idx+1}：长度{len(arc)}字符，不拆分")

        safe_info(f"文档预处理：识别到{len(archives)}条员工档案")
        return archives

    safe_info("文档预处理：未检测到员工分隔符，全文作为单条文档")
    return [text]


def get_file_split_result(text: str, is_employee_file: bool = False) -> Tuple[List[str], int]:
    if not text or not text.strip():
        safe_warning("get_file_split_result收到空文本，返回空结果")
        return [], 0

    if is_employee_file and config.ENABLE_EMPLOYEE_PREPROCESS:
        chunks = split_employee_archive(text)
    else:
        chunks = split_normal_text(text)

    if not chunks:
        text_stripped = text.strip()
        if text_stripped:
            safe_warning("分割后无有效块，使用全文兜底")
            chunks = [text_stripped]
        else:
            return [], 0

    total = len(chunks)
    safe_info(f"文档分割完成，共{total}块")
    return chunks, total
