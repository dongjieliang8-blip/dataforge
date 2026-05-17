"""Basic smoke tests for DataForge modules."""

import tempfile
import os
from pathlib import Path


def test_collect_data_files():
    from src.utils import collect_data_files

    with tempfile.TemporaryDirectory() as tmp:
        Path(tmp, "data.csv").write_text("id,name\n1,Alice\n2,Bob\n")
        Path(tmp, "image.png").write_bytes(b"\x89PNG\r\n")
        Path(tmp, ".git").mkdir()

        files = collect_data_files(tmp)
        paths = [f["path"] for f in files]
        assert "data.csv" in paths
        assert "image.png" not in paths


def test_llm_config_from_env():
    from src.llm.client import LLMConfig

    config = LLMConfig.from_env()
    assert config.model == "mimo-v2"
    assert "mimo" in config.base_url.lower() or "xiaomi" in config.base_url.lower()


def test_format_files_for_prompt():
    from src.utils import format_files_for_prompt

    files = [{
        "path": "data.csv",
        "size_bytes": 1024,
        "content": "id,name\n1,Alice",
    }]
    result = format_files_for_prompt(files)
    assert "data.csv" in result
    assert "id,name" in result


def test_format_profiles_for_prompt():
    from src.utils import format_profiles_for_prompt

    profiles = [{
        "path": "users.csv",
        "columns": ["id", "name"],
        "row_count": 50,
        "null_counts": {"id": 0, "name": 3},
    }]
    result = format_profiles_for_prompt(profiles)
    assert "users.csv" in result
    assert "null_counts" in result


def test_pipeline_imports():
    from src.pipeline import Pipeline
    from src.agents import profiler, architect, engineer, quality_agent, monitor
    assert Pipeline is not None
    assert profiler.SYSTEM_PROMPT
    assert architect.SYSTEM_PROMPT
    assert engineer.SYSTEM_PROMPT
    assert quality_agent.SYSTEM_PROMPT
    assert monitor.SYSTEM_PROMPT


def test_collect_data_profiles():
    from src.utils import collect_data_profiles

    with tempfile.TemporaryDirectory() as tmp:
        # Create a small CSV
        csv_path = os.path.join(tmp, "test.csv")
        with open(csv_path, "w") as f:
            f.write("id,name,value\n")
            f.write("1,Alice,10\n")
            f.write("2,,20\n")
            f.write("3,Charlie,30\n")

        profiles = collect_data_profiles(tmp)
        assert len(profiles) == 1
        assert "columns" in profiles[0]
        assert profiles[0]["row_count"] == 3


def test_demo_sample_data():
    from demo.sample_data import generate_demo_data

    with tempfile.TemporaryDirectory() as tmp:
        generate_demo_data(tmp)
        expected_files = ["users.csv", "orders.csv", "products.csv", "interactions.csv", "payments.csv"]
        for fname in expected_files:
            assert os.path.exists(os.path.join(tmp, fname)), f"Missing {fname}"
