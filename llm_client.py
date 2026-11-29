"""
LLM 客户端模块
负责调用大模型 API 生成 SQL。
将 LLM 调用封装为独立模块，便于后续切换不同模型或增加重试逻辑。
"""
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI


from config import LLM_CONFIG
from prompt_builder import build_prompt



class LLMClient:
    """LLM API 客户端"""

    def __init__(self):
        self.client = ChatOpenAI(
            api_key=LLM_CONFIG["api_key"],
            base_url=LLM_CONFIG["base_url"],
            model=LLM_CONFIG["model"]
        )
        self.temperature = LLM_CONFIG["temperature"]
        self.max_tokens = LLM_CONFIG["max_tokens"]

    def generate_sql(self, prompt: ChatPromptTemplate, user_input: str) -> str:
        """
        调用 LLM 生成 SQL

        Args:
            prompt: 构造好的 Prompt 模板
            user_input: 完整的用户输入

        Returns:
            提取后的纯 SQL 字符串
        """
        chain = prompt | self.client | StrOutputParser()
        result = chain.invoke(input={"user_question": user_input})

        # 提取 SQL：去除 markdown 代码块标记
        sql = re.sub(r"```sql|```", "", result).strip()
        return sql

if __name__ == "__main__":
    a = LLMClient().generate_sql("欧洲市场最近三个月的销售数量是多少")
    print(a)
