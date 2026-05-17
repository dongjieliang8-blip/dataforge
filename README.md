# DataForge — Multi-Agent Automated Data Pipeline Builder

[English](#english) | [中文](#chinese)

---

<a name="english"></a>
## English

**DataForge** is a multi-agent AI pipeline that orchestrates 5 specialized agents to build, validate, and monitor data pipelines with automated quality governance through structured long-chain reasoning.

```
Profiler → Architect → Engineer → Quality → Monitor
    │           │           │           │          │
    ▼           ▼           ▼           ▼          ▼
  Analyze    Design ETL   Generate    Run QC    Create
  Data       Pipeline     Transform   Checks    Monitoring
  Sources    DAGs         Code        Reports   Rules
```

### Architecture

| Agent | Role | Input | Output |
|-------|------|-------|--------|
| **Profiler** | Analyzes data sources, detects schemas, identifies quality issues (nulls, duplicates, type mismatches) | Raw data sources / schemas | Structured JSON profiling report |
| **Architect** | Designs ETL pipeline DAGs, selects transformation strategies, handles schema evolution | Profiler report | Batched pipeline plan with DAG structure |
| **Engineer** | Generates Python/SQL transformation code, handles data validation rules | Architect plan + source schemas | Production-ready transform code + configs |
| **Quality** | Runs data quality checks (completeness, accuracy, consistency, timeliness), generates quality reports | Engineer output + original profile | Quality verdict + detailed quality report |
| **Monitor** | Creates monitoring rules, anomaly detection configs, alerting thresholds | Quality report + pipeline plan | Monitoring configs + alert rules |

### Key Features

- **Long-chain reasoning**: Each agent consumes the previous agent's structured output, building a reasoning chain across 5 stages
- **Multi-agent collaboration**: 5 agents with distinct system prompts, roles, and output schemas
- **Structured inter-agent communication**: All agent outputs are JSON-serializable, enabling pipelining and audit trails
- **Data quality governance**: Automated checks for completeness, accuracy, consistency, and timeliness
- **Schema evolution awareness**: Architect handles forward/backward compatibility in pipeline design

### Quick Start

```bash
# Clone
git clone https://github.com/dongjieliang8-blip/dataforge.git
cd dataforge

# Install
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env: set MIMO_API_KEY=tp-xxx

# Run full pipeline on sample data
python -m src.main run ./demo/sample_data.py

# Run profiler only (dry run)
python -m src.main profile ./demo/sample_data.py

# Check config
python -m src.main config
```

### Demo Output

```
╭──────────────────────────────────────────╮
│ STAGE 1/5: Profiler Agent — analyzing    │
│ data sources                             │
╰──────────────────────────────────────────╯
┌─────────────── Profiler Results ─────────┐
│ Tables Profiled   │ 5                     │
│ Total Rows        │ 12,450                │
│ Null Issues       │ 23                    │
│ Duplicate Issues  │ 8                     │
│ Type Mismatches   │ 5                     │
└──────────────────────────────────────────┘

╭──────────────────────────────────────────╮
│ STAGE 2/5: Architect Agent — designing   │
│ ETL pipeline DAG                         │
╰──────────────────────────────────────────╯
Strategy: Staged quality-first ETL pipeline...
Stages planned: 4
  • Stage 1: Source ingestion & deduplication
  • Stage 2: Type correction & null handling
  • Stage 3: Business rule transformations
  • Stage 4: Aggregation & output

... (Stages 3, 4 & 5) ...

Pipeline Complete — Time: 31.2s — Quality Verdict: PASSED
```

### Requirements

- Python 3.10+
- Mimo API key ([token-plan-cn.xiaomimimo.com](https://token-plan-cn.xiaomimimo.com))

### Token Consumption

A full pipeline run on a ~5-table dataset consumes approximately 3-8 million tokens across all 5 agents, depending on data complexity and quality issue count.

---

<a name="chinese"></a>
## 中文

**DataForge** 是一个多 Agent 协作的 AI 数据管道自动构建与质量治理流水线，通过 5 个角色分工明确的 Agent 实现数据分析→管道设计→代码生成→质量检查→监控部署的完整自动化闭环。

### 架构

```
Profiler（分析员） → Architect（架构师） → Engineer（工程师） → Quality（质量员） → Monitor（监控员）
    │                    │                    │                    │                   │
    ▼                    ▼                    ▼                    ▼                   ▼
  分析数据源           设计 ETL            生成转换代码         运行质量检查          创建监控规则
  检测 Schema          管道 DAG            处理验证规则         生成质量报告          异常检测配置
  识别质量问题         选择转换策略                                               告警阈值
```

### Agent 职责

| Agent | 核心能力 |
|-------|---------|
| **Profiler** | 分析数据源结构，检测 Schema，识别空值、重复、类型不匹配等质量问题 |
| **Architect** | 基于分析报告设计 ETL 管道 DAG，选择转换策略，处理 Schema 演进 |
| **Engineer** | 根据方案生成 Python/SQL 转换代码，实现数据验证规则 |
| **Quality** | 运行完整性、准确性、一致性、时效性质量检查，生成质量报告 |
| **Monitor** | 创建监控规则、异常检测配置、告警阈值，保障管道运行稳定 |

### 核心亮点

- **长链推理**：每个 Agent 消费上一个 Agent 的结构化输出，形成跨 5 阶段的推理链路
- **多 Agent 协作**：5 个 Agent 拥有独立的系统提示词、角色定义和输出 Schema
- **结构化通信**：所有 Agent 间通信均为 JSON 格式，可追溯、可审计
- **质量治理**：自动化覆盖完整性、准确性、一致性、时效性四大质量维度
- **Schema 演进**：架构师自动处理前向/后向兼容性设计

### 快速开始

```bash
git clone https://github.com/dongjieliang8-blip/dataforge.git
cd dataforge
pip install -r requirements.txt
cp .env.example .env
# 编辑 .env 填入 MIMO_API_KEY=tp-xxx
python -m src.main run ./demo/sample_data.py
```

### 技术栈

- **LLM**: Mimo API（兼容 OpenAI SDK）
- **CLI**: Click + Rich
- **数据处理**: pandas + pyarrow
- **语言**: Python 3.10+
- **Token 消耗**: 完整流水线运行约消耗 300-800 万 Token

---

## License

MIT
