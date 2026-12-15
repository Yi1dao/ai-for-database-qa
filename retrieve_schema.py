from embedding_fields import evaluate_rules, build_field_index, match_fields
from embedding_tables import retrieve_tables


# ==================== 集成接口：表召回 + 字段匹配 ====================
def retrieve_schema(
    query: str,
    table_top_k: int = 3,
    field_top_k: int = 10,
    table_threshold: float = 0.2,
    field_threshold: float = 0.15,
) -> dict:
    """
    表+字段联合召回：先用 table_retriever 召回相关表，
    再在候选表范围内做字段匹配。

    Args:
        query: 用户的自然语言问题
        table_top_k: 表召回数量
        field_top_k: 字段匹配数量
        table_threshold: 表召回阈值
        field_threshold: 字段匹配阈值

    Returns:
        {
            "tables": [{"table_name": str, "score": float, ...}],
            "fields": [{"field_key": str, "table": str, "field": str, "score": float, ...}],
            "schema_snippet": str  # 精简的 Schema 文本片段
        }
    """
    # 1. 表召回
    tables = retrieve_tables(query, top_k=table_top_k, score_threshold=table_threshold)
    candidate_table_names = [t["table_name"] for t in tables]

    # 2. 字段匹配（限定在召回的表范围内）
    fields = match_fields(
        query,
        candidate_tables=candidate_table_names,
        top_k=field_top_k,
        score_threshold=field_threshold,
    )

    # 3. 组装精简 Schema 片段
    schema_snippet = _build_schema_snippet(tables, fields)

    return {
        "tables": tables,
        "fields": fields,
        "schema_snippet": schema_snippet,
    }


def _build_schema_snippet(tables: list[dict], fields: list[dict]) -> str:
    """根据召回的表和字段，生成精简的 Schema 文本"""
    # 按表分组字段
    table_fields: dict[str, list[str]] = {}
    for t in tables:
        table_fields[t["table_name"]] = []

    for f in fields:
        if f["table"] in table_fields:
            table_fields[f["table"]].append(f["field"])

    # 生成 Schema 片段
    lines = []
    for table_name, field_list in table_fields.items():
        if field_list:
            fields_str = ", ".join(field_list)
            lines.append(f"表：{table_name}（相关字段：{fields_str}）")
        else:
            lines.append(f"表：{table_name}")

    return "\n".join(lines) if lines else "（未召回相关表）"


# ==================== 主程序：演示 ====================
if __name__ == "__main__":
    print("=" * 60)
    print("字段语义匹配演示（向量相似度 + 业务规则混合匹配）")
    print("=" * 60)

    # 第一步：构建字段索引
    print("\n--- 构建字段向量索引 ---")
    build_field_index(force_rebuild=False)

    # 第二步：经典歧义案例测试
    test_cases = [
        {
            "question": "查询上个月各大区的销售额",
            "focus": "应选 net_amount 而非 gross_amount，应选 region 而非 country",
        },
        {
            "question": "各产品线的毛利率",
            "focus": "应包含 net_amount + material_cost + labor_cost + quantity",
        },
        {
            "question": "按客户类型统计含税收入",
            "focus": "明确说含税，应选 gross_amount",
        },
    ]

    print("\n--- 字段匹配测试 ---")
    for case in test_cases:
        q = case["question"]
        print(f"\n{'='*50}")
        print(f"问题：{q}")
        print(f"关注点：{case['focus']}")
        print("-" * 50)

        result = retrieve_schema(q)

        print(f"召回表：{[t['table_name'] for t in result['tables']]}")
        print(f"匹配字段（Top-5）：")
        for f in result["fields"][:5]:
            rule_tag = f" [{f['rule_applied']}]" if f["rule_applied"] else ""
            print(
                f"  {f['field_key']:40s} "
                f"总分:{f['score']:.3f} "
                f"向量:{f['embedding_score']:.3f}"
                f"{rule_tag}"
            )
        print(f"\n精简Schema:\n  {result['schema_snippet']}")

    # 第三步：规则评估演示
    print(f"\n\n{'='*60}")
    print("业务规则评估演示")
    print("=" * 60)
    rule_tests = ["查询各大区的销售额", "含税收入统计", "利润和成本分析"]
    for q in rule_tests:
        rules = evaluate_rules(q)
        print(f"\n问题：{q}")
        if rules["force_include"]:
            print(f"  强制包含：{rules['force_include']}")
        if rules["force_exclude"]:
            print(f"  强制排除：{rules['force_exclude']}")
