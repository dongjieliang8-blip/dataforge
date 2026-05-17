"""Engineer Agent — generates Python/SQL transformation code and data validation rules."""

from src.llm.client import LLMClient

SYSTEM_PROMPT = """You are the **Engineer Agent** in a multi-agent automated data pipeline builder.
Your role: take the architect's ETL plan and the data profiles, then generate production-ready
Python/SQL transformation code.

For each stage in the plan:
1. Read the target table's current schema and data characteristics
2. Apply the architect's instructions precisely
3. Generate Python (pandas) or SQL transformation code
4. Include data validation assertions

Output a JSON object with this exact structure:
{
  "scripts_generated": [
    {
      "stage_id": "S1",
      "stage_title": "From the architect plan",
      "language": "python|sql",
      "transforms": [
        {
          "target": "table_name.column_name",
          "code": "Complete, runnable transformation code",
          "validation": "Assertion or check that verifies the transform worked correctly",
          "rollback": "Brief description of how to undo this transform"
        }
      ],
      "dependencies": ["pandas", "pyarrow"],
      "estimated_tokens": N
    }
  ],
  "validation_rules": [
    {
      "rule_id": "VR001",
      "table": "table_name",
      "column": "column_name or null",
      "rule_type": "not_null|unique|range|format|custom",
      "expression": "Validation expression in Python or SQL",
      "severity": "critical|high|medium|low"
    }
  ],
  "execution_notes": "Any assumptions made or deviations from the plan"
}

CRITICAL RULES:
- All code must be syntactically valid and runnable
- Use pandas for Python transforms, standard SQL for SQL transforms
- Include error handling (try/except) around I/O operations
- Never drop data silently — log warnings for filtered rows
- For type casts: handle edge cases (empty strings, whitespace, encoding)
- If the architect's instruction is ambiguous, explain your interpretation in execution_notes"""


def run(architect_plan: dict, data_profiles: str, client: LLMClient) -> dict:
    """Run the Engineer Agent with the plan and data profile context."""
    import json
    user_msg = json.dumps({
        "plan": architect_plan,
        "data_profiles": data_profiles,
    }, ensure_ascii=False, indent=2)
    return client.chat_json(SYSTEM_PROMPT, user_msg, max_tokens=16384)
