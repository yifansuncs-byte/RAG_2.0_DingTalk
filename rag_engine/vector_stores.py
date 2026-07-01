"""
向量存储服务 兼容版
新增分页读取全部文档，分批提取人名，解决长文本截断漏统计员工
"""
import re
from langchain_chroma import Chroma
import config_data as config

class VectorStoreService(object):
    def __init__(self, embedding):
        self.embedding = embedding
        self.vector_store = Chroma(
            collection_name=config.collection_name,
            embedding_function=self.embedding,
            persist_directory=config.persist_directory,
        )
    def get_retriever(self):
        """普通相似度检索器，日常问答使用"""
        return self.vector_store.as_retriever(search_kwargs={"k": 20})

    # 文本清洗过滤不可见脏字符
    def clean_single_text(self, raw_text: str) -> str | None:
        if not raw_text:
            return None
        clean_str = re.sub(config.CLEAN_TEXT_REG, "", raw_text)
        clean_str = clean_str.strip()
        if len(clean_str) == 0:
            return None
        return clean_str

    # 安全分批写入向量库（阿里云embedding单批最大10条）
    def safe_batch_add_texts(self, texts: list[str], metadatas: list[dict]):
        valid_texts = []
        valid_metas = []
        for text, meta in zip(texts, metadatas):
            clean_t = self.clean_single_text(text)
            if clean_t is not None:
                valid_texts.append(clean_t)
                valid_metas.append(meta)
        if len(valid_texts) == 0:
            return
        batch_size = config.EMBED_BATCH_MAX
        for start in range(0, len(valid_texts), batch_size):
            end = start + batch_size
            batch_text = valid_texts[start:end]
            batch_meta = valid_metas[start:end]
            self.vector_store.add_texts(texts=batch_text, metadatas=batch_meta)

    # 一次性读取全部文档（旧全局接口，保留兼容）
    def get_all_documents(self):
        collection = self.vector_store._collection
        all_data = collection.get(include=["documents", "metadatas"])
        docs = []
        for idx, doc_text in enumerate(all_data["documents"]):
            docs.append({
                "page_content": doc_text,
                "metadata": all_data["metadatas"][idx] if all_data["metadatas"] else {}
            })
        return docs

    # 分页读取文档【核心新增：分批加载，避免超长文本截断】
    def get_all_documents_page(self, page_size=50):
        collection = self.vector_store._collection
        total_count = collection.count()
        all_docs = []
        for offset in range(0, total_count, page_size):
            page_data = collection.get(
                limit=page_size,
                offset=offset,
                include=["documents", "metadatas"]
            )
            for idx, doc_text in enumerate(page_data["documents"]):
                all_docs.append({
                    "page_content": doc_text,
                    "metadata": page_data["metadatas"][idx] if page_data["metadatas"] else {}
                })
        return all_docs, total_count
    
    # 获取已向量化文档列表（按文件名去重，显示最新时间）
    def get_document_list(self):
        collection = self.vector_store._collection
        total_count = collection.count()
        if total_count == 0:
            return [], 0
        
        doc_map = {}
        for offset in range(0, total_count, 100):
            page_data = collection.get(
                limit=100,
                offset=offset,
                include=["metadatas"]
            )
            for meta in page_data["metadatas"]:
                if not meta:
                    continue
                filename = meta.get("source", "未知文档")
                create_time = meta.get("cteate_time", "") or meta.get("create_time", "")
                chunk_count = doc_map.get(filename, {}).get("chunk_count", 0) + 1
                existing_time = doc_map.get(filename, {}).get("time", "")
                latest_time = max(create_time, existing_time) if (create_time and existing_time) else (create_time or existing_time)
                doc_map[filename] = {
                    "filename": filename,
                    "time": latest_time,
                    "chunk_count": chunk_count
                }
        
        doc_list = sorted(doc_map.values(), key=lambda x: x.get("time", ""), reverse=True)
        return doc_list, len(doc_map)

# 全局单例向量服务
vec_service = VectorStoreService(config.embedding_model)

# 对外导出原有检索接口
def get_retriever():
    return vec_service.get_retriever()

# 导出全量读取接口（兼容旧代码）
def get_all_documents():
    return vec_service.get_all_documents()

# 导出分页读取接口，用于分批统计员工
def get_all_documents_page(page_size=50):
    return vec_service.get_all_documents_page(page_size)

# 导出文档列表接口
def get_document_list():
    return vec_service.get_document_list()