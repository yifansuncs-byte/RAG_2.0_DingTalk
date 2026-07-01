"""
知识库
"""
import os
import datetime
import config_data as config
import hashlib
from langchain_chroma import Chroma
from langchain_community.embeddings import DashScopeEmbeddings
from langchain_text_splitters import RecursiveCharacterTextSplitter
from vector_stores import VectorStoreService

def check_md5(md5_str: str):
    """
    检查MD5字符串是否已经被处理过
    :return:  False:md5未处理  True:md5处理过
    """
    if not os.path.exists(config.md5_path):
        open(config.md5_path, 'w', encoding='utf-8').close()
        return False
    else:
        for line in open(config.md5_path, 'r', encoding='utf-8').readlines():
            line = line.strip()
            if line == md5_str:
                return True
        return False

def save_md5(md5_str: str):
    """
    将传入的MD5字符串,记录到文件中保存
    """
    with open(config.md5_path, 'a', encoding='utf-8') as f:
        f.write(md5_str + '\n')

def get_string_md5(input_str: str, encoding='utf-8'):
    """获取传入的字符串转换为MD5字符串"""
    bytes_str = input_str.encode(encoding=encoding)
    md5_object = hashlib.md5()
    md5_object.update(bytes_str)
    md5_str = md5_object.hexdigest()
    return md5_str

class KnowledgeBaseService(object):
    """
    知识库服务
    """
    def __init__(self):
        os.makedirs(config.persist_directory, exist_ok=True)
        self.chrome = Chroma(
            collection_name=config.collection_name,
            embedding_function=config.embedding_model,  # 使用配置中的embedding模型
            persist_directory=config.persist_directory,
        )
        # 实例化向量服务，调用分批清洗写入
        self.vec_service = VectorStoreService(config.embedding_model)
        self.spliter = RecursiveCharacterTextSplitter(
            chunk_size=config.chunk_size,
            chunk_overlap=config.chunk_overlap,
            length_function=len,
            separators=config.separator,
        )

    def update(self, data, filename):
        """将传入的字符向量化,存入向量数据库"""
        md5_hex = get_string_md5(data)
        if check_md5(md5_hex):
            return {"status": "skip", "msg": f"{filename} 已存在，跳过入库"}
        if len(data) > config.max_split_length:
            knowledge_chunks: list[str] = self.spliter.split_text(data)
        else:
            knowledge_chunks = [data]
        metadata = {
            "source": filename,
            "cteate_time": datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "operator": "RAG",
        }
        meta_list = [metadata for _ in knowledge_chunks]
        # 调用带清洗+分批的安全写入
        try:
            self.vec_service.safe_batch_add_texts(texts=knowledge_chunks, metadatas=meta_list)
            save_md5(md5_hex)
            return {"status": "success", "msg": f"{filename} 入库完成，有效分块{len(knowledge_chunks)}条"}
        except Exception as e:
            return {"status": "fail", "msg": f"{filename} 向量化接口异常：请求参数错误，请检查文本内容和模型配置，原始错误：{str(e)}"}

    # 新增静态方法 process_file，适配app_qa.py调用
    @staticmethod
    def process_file(file_name: str, full_text: str):
        kb = KnowledgeBaseService()
        return kb.update(full_text, file_name)

if __name__ == '__main__':
    kbs = KnowledgeBaseService()
    result = kbs.update("测试文本", "测试.txt")
    print(result)