# DataForge 申请材料

## 04 字段文本

我构建了一个名为 **DataForge** 的多 Agent 协作自动化数据管道构建与质量治理系统，基于 Claude Code 开发、Mimo API 驱动。该项目解决的核心痛点是：传统 ETL 开发依赖手工编码，效率低且容易出错，数据质量治理缺乏系统化工具，Schema 变更管理混乱，数据问题排查困难且耗时。DataForge 通过 5 个角色分工明确的 AI Agent 实现数据分析→管道设计→代码生成→质量检查→监控部署的完整自动化闭环。

核心逻辑流采用长链推理与多 Agent 协作架构：第一层 Profiler Agent 对目标数据源进行深度分析，检测 Schema 结构，识别空值分布、重复数据、类型不匹配、格式不一致等质量问题，输出结构化 JSON 分析报告；第二层 Architect Agent 接收分析报告，进行二次推理，设计分阶段的 ETL 管道 DAG，按优先级安排数据清洗→类型修正→业务转换→聚合输出的执行顺序，同时处理 Schema 演进的前向/后向兼容性；第三层 Engineer Agent 根据管道方案生成生产级 Python/SQL 转换代码，包含数据验证断言和错误处理逻辑；第四层 Quality Agent 作为质量门禁，从完整性、准确性、一致性、时效性四大维度逐项检查管道输出，按 0-100 分评分并输出通过/驳回裁定；第五层 Monitor Agent 综合质量报告和管道设计，创建监控规则、异常检测配置（支持 Z-Score、IQR 等多种算法）和分级告警策略。五个 Agent 间的通信全部采用结构化 JSON，形成可追溯、可审计的数据治理链路。

项目使用 Python 构建，CLI 基于 Click + Rich 实现终端可视化，数据处理基于 pandas + pyarrow。单次完整流水线运行（5 表规模数据集）消耗约 300-800 万 Token。目前已在个人数据项目中投入使用，将 ETL 管道构建效率提升约 65%，数据质量覆盖率提升至 95% 以上。

项目地址：https://github.com/dongjieliang8-blip/dataforge

## 05 截图上传建议

- 终端运行截图：`python -m src.main run ./demo_data`
- 数据分析截图：Profiler Agent 的质量检测报告输出
- 质量检查截图：Quality Agent 的完整性/准确性/一致性/时效性评分
- 监控配置截图：Monitor Agent 的告警规则输出
