"""
LLM 客户端模块
负责调用大模型 API 生成 SQL。
将 LLM 调用封装为独立模块，便于后续切换不同模型或增加重试逻辑。
"""
import re

from langchain_core.output_parsers import StrOutputParser
from langchain_core.prompts import ChatPromptTemplate
from langchain_openai import ChatOpenAI

import prompt_builder
from config import LLM_CONFIG
from typing import Generator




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

    def generate_sql(self, prompt: ChatPromptTemplate, user_question: str) -> str:
        """
        调用 LLM 生成 SQL

        Args:
            prompt: 构造好的 Prompt 模板
            user_question: 用户输入的问题

        Returns:
            提取后的纯 SQL 字符串
        """
        chain = prompt | self.client | StrOutputParser()
        result = chain.invoke(input={"user_question": user_question})

        # 提取 SQL：去除 markdown 代码块标记
        sql = re.sub(r"```sql|```", "", result).strip()
        return sql

    def generate_sql_stream(self, prompt: ChatPromptTemplate, user_question: str) -> Generator[str, None, None]:
        """
        调用 LLM 流式生成 SQL（逐 chunk 产出）
         Args:
            prompt: 构造好的 Prompt 模板
            user_question: 用户输入的问题
        """
        self.client = ChatOpenAI(
            api_key=LLM_CONFIG["api_key"],
            base_url=LLM_CONFIG["base_url"],
            model=LLM_CONFIG["model"],
            streaming=True
        )
        chain = prompt | self.client | StrOutputParser()
        stream = chain.stream(input={"user_question": user_question})

        for chunk in stream:
            if chunk  is not None:
                yield chunk


if __name__ == "__main__":
    prompt = prompt_builder.build_prompt(use_rules=True, use_guards=True)
    result = LLMClient().generate_sql(prompt, "欧洲市场最近三个月的销售数量是多少")
    print(result)
