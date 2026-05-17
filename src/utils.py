"""Shared utilities for data pipeline analysis."""

import os
from pathlib import Path


DATA_EXTENSIONS = {
    ".csv", ".tsv", ".json", ".jsonl", ".parquet",
    ".xlsx", ".xls", ".sql", ".py", ".yaml", ".yml",
    ".avro", ".orc", ".txt",
}

IGNORE_DIRS = {
    ".git", "__pycache__", "node_modules", ".venv", "venv",
    "dist", "build", ".next", ".nuxt", "vendor", "target",
}


def collect_data_files(root: str, max_size_kb: int = 500) -> list[dict]:
    """Walk a directory and collect data-related files with metadata."""
    files = []
    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            ext = Path(fname).suffix.lower()
            if ext not in DATA_EXTENSIONS:
                continue
            full_path = os.path.join(dirpath, fname)
            try:
                size = os.path.getsize(full_path)
                if size > max_size_kb * 1024:
                    continue
                with open(full_path, "r", encoding="utf-8", errors="replace") as f:
                    content = f.read()
                rel_path = os.path.relpath(full_path, root)
                files.append({
                    "path": rel_path,
                    "size_bytes": size,
                    "extension": ext,
                    "content": content[:5000],  # Preview first 5000 chars
                })
            except (OSError, UnicodeDecodeError):
                continue
    return files


def collect_data_profiles(root: str) -> list[dict]:
    """Collect and profile data files using pandas when available."""
    profiles = []
    try:
        import pandas as pd
        has_pandas = True
    except ImportError:
        has_pandas = False

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [d for d in dirnames if d not in IGNORE_DIRS]
        for fname in filenames:
            ext = Path(fname).suffix.lower()
            full_path = os.path.join(dirpath, fname)
            rel_path = os.path.relpath(full_path, root)

            profile = {
                "path": rel_path,
                "extension": ext,
                "size_bytes": os.path.getsize(full_path),
            }

            if has_pandas and ext in {".csv", ".tsv", ".json", ".jsonl"}:
                try:
                    sep = "\t" if ext == ".tsv" else ","
                    if ext == ".jsonl":
                        df = pd.read_json(full_path, lines=True)
                    elif ext == ".json":
                        df = pd.read_json(full_path)
                    else:
                        df = pd.read_csv(full_path, sep=sep, nrows=1000)

                    profile["columns"] = list(df.columns)
                    profile["row_count"] = len(df)
                    profile["dtypes"] = {col: str(dtype) for col, dtype in df.dtypes.items()}
                    profile["null_counts"] = df.isnull().sum().to_dict()
                    profile["duplicate_rows"] = int(df.duplicated().sum())

                    # Sample values for string columns
                    sample = {}
                    for col in df.select_dtypes(include=["object"]).columns:
                        unique_vals = df[col].dropna().unique()
                        sample[col] = [str(v) for v in unique_vals[:5]]
                    profile["sample_values"] = sample
                except Exception as e:
                    profile["error"] = str(e)

            profiles.append(profile)
    return profiles


def format_files_for_prompt(files: list[dict], max_chars: int = 60000) -> str:
    """Format collected files into a prompt-friendly string."""
    parts = []
    total = 0
    for f in files:
        block = f"\n### {f['path']} (size: {f.get('size_bytes', '?')} bytes)\n```\n{f.get('content', '')[:3000]}\n```\n"
        if total + len(block) > max_chars:
            block = f"\n### {f['path']} [PREVIEW]\n```\n{f.get('content', '')[:1000]}\n...\n```\n"
        parts.append(block)
        total += len(block)
        if total > max_chars:
            break
    return "\n".join(parts)


def format_profiles_for_prompt(profiles: list[dict], max_chars: int = 60000) -> str:
    """Format data profiles into a prompt-friendly string."""
    import json
    parts = []
    total = 0
    for p in profiles:
        block = f"\n### {p['path']}\n```json\n{json.dumps(p, ensure_ascii=False, indent=2)[:4000]}\n```\n"
        if total + len(block) > max_chars:
            block = f"\n### {p['path']} [TRUNCATED]\n```\n{json.dumps(p, ensure_ascii=False)[:2000]}\n...\n```\n"
        parts.append(block)
        total += len(block)
        if total > max_chars:
            break
    return "\n".join(parts)
