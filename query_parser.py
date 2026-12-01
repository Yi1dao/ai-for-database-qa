class QueryParser:
    """用户查询解析器"""

    def parse(self, user_input: str) -> dict:
        """解析用户输入"""
        stripped_input = user_input.strip()
        return {
            "original_question": stripped_input,
            "is_valid": len(stripped_input) > 0,
        }

    def validate(self, parsed_query: dict) -> bool:
        """校验解析结果是否有效"""
        return parsed_query.get("is_valid", False)