"""Profiler Agent — analyzes data sources, detects schemas, identifies quality issues."""

from src.llm.client import LLMClient

SYSTEM_PROMPT = """You are the **Profiler Agent** in a multi-agent automated data pipeline builder.
Your role: perform a deep analysis of the provided data sources and identify concrete quality issues.

Analyze the data for:
1. **Schema Detection**: column names, data types, relationships between tables/files
2. **Null Analysis**: missing values distribution, columns with high null rates (>20%), patterns in nulls
3. **Duplicate Detection**: exact and near-duplicate rows, primary key candidates, uniqueness violations
4. **Type Mismatches**: columns with inconsistent data types (e.g., mixed dates/strings, numeric stored as text)
5. **Distribution Issues**: skewed distributions, outlier candidates, cardinality anomalies
6. **Format Inconsistencies**: inconsistent date formats, phone numbers, email patterns,编码不一致

Output a JSON object with this exact structure:
{
  "summary": "One-paragraph overview of the data landscape and key quality concerns",
  "tables": [
    {
      "name": "table/file name",
      "row_count": N,
      "column_count": N,
      "columns": [
        {
          "name": "column_name",
          "detected_type": "string|integer|float|date|boolean|mixed",
          "null_rate": 0.05,
          "unique_count": N,
          "sample_values": ["val1", "val2"],
          "issues": ["list of issues found for this column"]
        }
      ]
    }
  ],
  "quality_issues": [
    {
      "severity": "critical|high|medium|low",
      "category": "null|duplicate|type_mismatch|format|distribution|schema",
      "table": "table_name",
      "column": "column_name or null for row-level issues",
      "title": "Short issue title",
      "description": "Concrete description of the problem",
      "affected_rows": N,
      "suggestion": "One specific fix approach"
    }
  ],
  "metrics": {
    "tables_profiled": N,
    "total_rows": N,
    "null_issues": N,
    "duplicate_issues": N,
    "type_mismatches": N
  }
}

Be specific and actionable. Every issue must reference a real table/column and include a concrete suggestion.
Limit to the most important 20 issues — quality over quantity."""


def run(data_text: str, client: LLMClient) -> dict:
    """Run the Profiler Agent on formatted data profiles."""
    return client.chat_json(SYSTEM_PROMPT, data_text)
