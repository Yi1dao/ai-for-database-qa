import os

from langchain_chroma import Chroma
from langchain_openai import OpenAIEmbeddings

from config import LLM_CONFIG


def get_chroma_persist_dir(name: str) :
    chroma_persist_dir = os.path.join(os.path.dirname(__file__), "chroma_db", name)
    return chroma_persist_dir


def get_vectorstore(chroma_persist_dir:str) -> Chroma:
    embeddings = OpenAIEmbeddings(
        model=LLM_CONFIG["embedding_model"],
        base_url=LLM_CONFIG["embedding_url"],
        api_key=LLM_CONFIG["embedding_api_key"],
        check_embedding_ctx_length=False,  # 关键：不把文本转成 token id
        model_kwargs={"encoding_format": "float"},  # 新增：强制 float 编码
    )
    return Chroma(
        collection_name="table_descriptions",
        embedding_function=embeddings,
        persist_directory=chroma_persist_dir,
        collection_metadata={"hnsw:space": "cosine"},  # 使用 cosine 距离
        relevance_score_fn=_cosine_relevance_score_fn,  # 转换为余弦相似度
    )

def _cosine_relevance_score_fn(distance: float) -> float:
    """
    将 ChromaDB 的 cosine 距离转换为余弦相似度。

    ChromaDB 在 hnsw:space=cosine 模式下，distance = 1 - cosine_similarity。
    因此 cosine_similarity = 1 - distance，值域 [-1, 1]，
    """
    return 1 - distance