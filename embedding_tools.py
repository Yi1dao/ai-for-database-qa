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

    """余弦距离 → [0,1] 相似度得分。

    Chroma 的 cosine 距离范围是 [0, 2]，直接 1-distance 会产生负数，
    因此除以 2 归一化，保证分数落在 [0, 1] 区间。
    """
    return 1.0 - distance / 2.0
