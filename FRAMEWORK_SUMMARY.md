# CALMB Framework Summary

[中文](#中文说明) | [English](#english)

---

## English

## 🎯 Framework Goals

**CALMB (CLI Agent Long-Term Memory Benchmark)** is a standardized testing framework for evaluating the long-term memory capabilities of command-line AI agents.

### Core Values

1. **Unified Evaluation Standards**: Provide consistent evaluation benchmarks for different CLI Agents
2. **Extensibility**: Easily add new Agents, Tasks, and evaluation metrics
3. **Reproducibility**: Standardized testing process and data formats
4. **Practicality**: Direct feedback to product improvements

## 📂 Implemented Features

### ✅ Core Framework

- **Three-layer architecture**: Agent adapters + Task modules + Evaluators
- **Unified interfaces**: `BaseAgent`, `BaseTask`, `BaseEvaluator` abstract base classes
- **Configuration system**: YAML configuration files (`agents.yaml`, `tasks.yaml`)
- **Data format**: Standardized JSON dataset format

### ✅ Agent Support

- **Claude Code**: Full implementation, including command execution, output parsing, tool call extraction
- **Extension framework**: Other Agents (Cursor, Aider, OpenClaw) can be easily added

### ✅ Task Implementation

- **C1 QA**: Code Repository History QA
  - 7 question types (single-hop, multi-hop, temporal, tech decision, dependency, adversarial, file history)
  - Sample dataset (5 questions)
  - Complete data loading and prompt formatting

### ✅ Evaluator Implementation

- **QA Evaluator**: Question answering task evaluator
  - Exact Match
  - String Similarity (based on SequenceMatcher)
  - F1 Score (based on token overlap)
  - Results breakdown by question type
  - Result save/load

### ✅ Run Scripts

- **`run_test.py`**: Main test script
  - Support for single Task or entire Tier
  - Support for limiting number of questions (quick testing)
  - Result output and saving

### ✅ Documentation

- **README.md**: Project overview and feature introduction
- **QUICK_START.md**: 5-minute quick start guide
- **ADD_AGENT.md**: Detailed tutorial for adding new Agent
- **ADD_TASK.md**: Detailed tutorial for adding new Task
- **FRAMEWORK_DESIGN.md**: Detailed framework design document
- **ARCHITECTURE.md**: Architecture overview
- **DEMO.md**: Feature demos

## 📋 Features To Be Implemented

### ⏳ Core Tier Tasks (Priority: High)

- **C2**: Project Event Graph Summarization
- **C3**: Tool-Use Memory
- **C4**: Preference Consistency
- **C5**: Adversarial Memory Probing

### ⏳ Extended Tier Tasks (Priority: Medium)

- **E1**: Cross-Channel Message Tracking
- **E2**: Email & Calendar Memory
- **E3**: Multi-Platform Identity Consistency
- **E4**: Proactive Notification Memory
- **E5**: Cross-Service Data Integration

### ⏳ Agent Support (Priority: High)

- **Cursor**: Adapter implementation
- **Aider**: Adapter implementation
- **OpenClaw**: Adapter implementation (supports Extended Tier)

### ⏳ Datasets (Priority: High)

- **Complete C1 dataset**: 100+ questions (currently only 5 examples)
- **C2-C5 datasets**: 50-100 test cases per task
- **E1-E5 datasets**: Extended Tier datasets
- **Data generation script**: Automatically generate test data

### ⏳ Evaluators (Priority: Medium)

- **Summary Evaluator**: Full implementation (FactScore, ROUGE, causal accuracy)
- **Tool Evaluator**: Tool-use memory evaluation
- **Preference Evaluator**: Preference consistency evaluation
- **Adversarial Evaluator**: Adversarial probing evaluation

### ⏳ Visualization (Priority: Medium)

- **HTML report generation**: `scripts/visualize.py`
- **Cross-Agent comparison charts**
- **Performance trend analysis**

### ⏳ Other Features (Priority: Low)

- **Unit tests**: Complete test coverage
- **CI/CD**: Automated testing workflow
- **Web UI**: Interactive testing interface
- **Distributed testing**: Multi-machine parallel execution

## 🚀 Quick Start

### 1. Installation

```bash
cd calmb-framework
pip install -e .
```

### 2. Run Example Test

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

### 3. View Results

```bash
cat results/claude_code_c1_qa_*.json | jq .
```

## 📊 Current Status

| Component | Progress | Description |
|-----------|----------|-------------|
| Core Framework | ✅ 100% | Three-layer architecture complete |
| Claude Code Agent | ✅ 100% | Full implementation |
| C1 QA Task | ✅ 100% | Full implementation (with sample dataset) |
| QA Evaluator | ✅ 100% | Full implementation |
| C2-C5 Tasks | ⏳ 20% | Structure defined, to be implemented |
| E1-E5 Tasks | ⏳ 0% | To be implemented |
| Other Agents | ⏳ 0% | To be implemented |
| Datasets | ⏳ 10% | Only C1 sample dataset |
| Visualization | ⏳ 0% | To be implemented |
| Unit Tests | ⏳ 0% | To be implemented |

**Overall Progress**: ~**30%**

## 🎓 Core Concepts

### Agent

Unified adapter for CLI Agents, responsible for:
- Executing user prompts
- Returning standardized responses
- Managing context and state

### Task

Definition of evaluation tasks, responsible for:
- Loading test datasets
- Formatting prompts
- Returning corresponding evaluator

### Evaluator

Evaluating Agent answer quality, responsible for:
- Computing evaluation metrics
- Generating evaluation reports
- Breaking down results by question type

### TestCase

Contains:
- Project context
- Session history
- Question list

### Question

Contains:
- Question text
- Standard answer
- Acceptable answer list

## 🔑 Key Design Decisions

### 1. Why Choose Three-Layer Architecture?

**Decoupling**: Agent, Task, Evaluator are completely independent and can be modified and extended separately.

### 2. Why Use JSON Data Format?

**Universality**: Easy for human editing, machine parsing, version control.

### 3. Why Distinguish Core Tier and Extended Tier?

**Applicability**: Core Tier applies to all CLI Agents, Extended Tier only applies to multi-channel agents (like OpenClaw).

### 4. Why Support Multiple Acceptable Answers?

**Flexibility**: AI answers may have multiple correct expressions.

### 5. Why Need Human Annotation?

**Quality Assurance**: Ensure accuracy and diversity of datasets.

## 📖 Documentation Navigation

| Document | Content | Target Audience |
|----------|---------|----------------|
| [README.md](README.md) | Project overview | Everyone |
| [QUICK_START.md](docs/QUICK_START.md) | 5-minute quick start | New users |
| [ADD_AGENT.md](docs/ADD_AGENT.md) | Add new Agent | Developers |
| [ADD_TASK.md](docs/ADD_TASK.md) | Add new Task | Developers |
| [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md) | Framework design details | Architects |
| [ARCHITECTURE.md](ARCHITECTURE.md) | Architecture overview | Architects |
| [DEMO.md](DEMO.md) | Feature demos | Everyone |
| [FRAMEWORK_SUMMARY.md](FRAMEWORK_SUMMARY.md) | This file | Everyone |

## 🤝 Contributing

Contributions welcome! Especially in these areas:

1. **Add new Agents** (Cursor, Aider, OpenClaw, etc.)
2. **Implement C2-C5 tasks**
3. **Create complete datasets**
4. **Implement visualization features**
5. **Write unit tests**

Please refer to [ADD_AGENT.md](docs/ADD_AGENT.md) and [ADD_TASK.md](docs/ADD_TASK.md).

## 📞 Contact

- **GitHub Issues**: Report bugs or request features
- **Pull Requests**: Submit code contributions
- **Email**: Technical questions and collaboration inquiries

## 📜 License

MIT License - See LICENSE file for details

---

**Last Updated**: 2026-02-09

**Version**: 0.1.0-alpha

**Status**: In Development

---

## 中文说明

## 🎯 框架目标

**CALMB (CLI Agent Long-Term Memory Benchmark)** 是一个用于评估命令行 AI 代理长期记忆能力的标准化测试框架。

### 核心价值

1. **统一评估标准**: 为不同 CLI Agent 提供一致的评估基准
2. **可扩展性**: 轻松添加新的 Agent、Task 和评估指标
3. **可重现性**: 标准化的测试流程和数据格式
4. **实用性**: 直接反馈到产品改进

## 📂 已实现的功能

### ✅ 核心框架

- **三层架构**: Agent 适配器 + Task 任务 + Evaluator 评估器
- **统一接口**: `BaseAgent`, `BaseTask`, `BaseEvaluator` 抽象基类
- **配置系统**: YAML 配置文件 (`agents.yaml`, `tasks.yaml`)
- **数据格式**: 标准化的 JSON 数据集格式

### ✅ Agent 支持

- **Claude Code**: 完整实现,包括命令执行、输出解析、工具调用提取
- **扩展框架**: 其他 Agent (Cursor、Aider、OpenClaw) 可轻松添加

### ✅ Task 实现

- **C1 QA**: 代码仓库历史问答
  - 7 种问题类型 (单跳、多跳、时间、技术决策、依赖、对抗、文件历史)
  - 示例数据集 (5 个问题)
  - 完整的数据加载和提示词格式化

### ✅ Evaluator 实现

- **QA Evaluator**: 问答任务评估器
  - Exact Match
  - String Similarity (基于 SequenceMatcher)
  - F1 Score (基于 token overlap)
  - 按问题类型分解结果
  - 结果保存/加载

### ✅ 运行脚本

- **`run_test.py`**: 主测试脚本
  - 支持单个 Task 或整个 Tier
  - 支持限制问题数量 (快速测试)
  - 结果输出和保存

### ✅ 文档

- **README.md**: 项目概览和功能介绍
- **QUICK_START.md**: 5 分钟快速开始指南
- **ADD_AGENT.md**: 添加新 Agent 的详细教程
- **ADD_TASK.md**: 添加新 Task 的详细教程
- **FRAMEWORK_DESIGN.md**: 框架设计详细文档
- **ARCHITECTURE.md**: 架构总览
- **DEMO.md**: 功能演示

## 📋 待实现的功能

### ⏳ Core Tier 任务 (优先级: 高)

- **C2**: 项目事件图摘要
- **C3**: 工具使用记忆
- **C4**: 用户偏好一致性
- **C5**: 对抗性记忆探测

### ⏳ Extended Tier 任务 (优先级: 中)

- **E1**: 跨通道消息追踪
- **E2**: 邮件与日历管理记忆
- **E3**: 多平台身份一致性
- **E4**: 主动通知与提醒记忆
- **E5**: 跨服务数据整合

### ⏳ Agent 支持 (优先级: 高)

- **Cursor**: 适配器实现
- **Aider**: 适配器实现
- **OpenClaw**: 适配器实现 (支持 Extended Tier)

### ⏳ 数据集 (优先级: 高)

- **完整 C1 数据集**: 100+ 问题 (当前只有 5 个示例)
- **C2-C5 数据集**: 每个任务 50-100 个测试用例
- **E1-E5 数据集**: Extended Tier 数据集
- **数据生成脚本**: 自动生成测试数据

### ⏳ 评估器 (优先级: 中)

- **Summary Evaluator**: 完整实现 (FactScore、ROUGE、因果准确率)
- **Tool Evaluator**: 工具使用记忆评估
- **Preference Evaluator**: 偏好一致性评估
- **Adversarial Evaluator**: 对抗性探测评估

### ⏳ 可视化 (优先级: 中)

- **HTML 报告生成**: `scripts/visualize.py`
- **跨 Agent 对比图表**
- **性能趋势分析**

### ⏳ 其他功能 (优先级: 低)

- **单元测试**: 完整的测试覆盖
- **CI/CD**: 自动化测试流程
- **Web UI**: 交互式测试界面
- **分布式测试**: 多机并行运行

## 🚀 快速上手

### 1. 安装

```bash
cd calmb-framework
pip install -e .
```

### 2. 运行示例测试

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

### 3. 查看结果

```bash
cat results/claude_code_c1_qa_*.json | jq .
```

## 📊 当前状态

| 组件 | 进度 | 说明 |
|------|------|------|
| 框架核心 | ✅ 100% | 三层架构完成 |
| Claude Code Agent | ✅ 100% | 完整实现 |
| C1 QA Task | ✅ 100% | 完整实现 (含示例数据集) |
| QA Evaluator | ✅ 100% | 完整实现 |
| C2-C5 Tasks | ⏳ 20% | 结构定义完成,待实现 |
| E1-E5 Tasks | ⏳ 0% | 待实现 |
| 其他 Agents | ⏳ 0% | 待实现 |
| 数据集 | ⏳ 10% | 只有 C1 示例数据集 |
| 可视化 | ⏳ 0% | 待实现 |
| 单元测试 | ⏳ 0% | 待实现 |

**总体进度**: 约 **30%**

## 🎓 核心概念

### Agent (代理)

CLI Agent 的统一适配器,负责:
- 执行用户提示词
- 返回标准化的响应
- 管理上下文和状态

### Task (任务)

评估任务的定义,负责:
- 加载测试数据集
- 格式化提示词
- 返回对应的评估器

### Evaluator (评估器)

评估 Agent 回答质量,负责:
- 计算评估指标
- 生成评估报告
- 按问题类型分解结果

### TestCase (测试用例)

包含:
- 项目上下文
- 会话历史
- 问题列表

### Question (问题)

包含:
- 问题文本
- 标准答案
- 可接受答案列表

## 🔑 关键设计决策

### 1. 为什么选择三层架构?

**解耦**: Agent、Task、Evaluator 完全独立,可以单独修改和扩展。

### 2. 为什么使用 JSON 数据格式?

**通用性**: 易于人工编辑、机器解析、版本控制。

### 3. 为什么区分 Core Tier 和 Extended Tier?

**适用性**: Core Tier 适用于所有 CLI Agent,Extended Tier 仅适用于多通道代理 (如 OpenClaw)。

### 4. 为什么支持多个可接受答案?

**灵活性**: AI 的回答可能有多种正确表达方式。

### 5. 为什么需要人工标注?

**质量保证**: 确保数据集的准确性和多样性。

## 📖 文档导航

| 文档 | 内容 | 适用人群 |
|------|------|---------|
| [README.md](README.md) | 项目概览 | 所有人 |
| [QUICK_START.md](docs/QUICK_START.md) | 5 分钟快速开始 | 新用户 |
| [ADD_AGENT.md](docs/ADD_AGENT.md) | 添加新 Agent | 开发者 |
| [ADD_TASK.md](docs/ADD_TASK.md) | 添加新 Task | 开发者 |
| [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md) | 框架设计详解 | 架构师 |
| [ARCHITECTURE.md](ARCHITECTURE.md) | 架构总览 | 架构师 |
| [DEMO.md](DEMO.md) | 功能演示 | 所有人 |
| [FRAMEWORK_SUMMARY.md](FRAMEWORK_SUMMARY.md) | 本文件 | 所有人 |

## 🤝 贡献

欢迎贡献!特别是以下方面:

1. **添加新 Agent** (Cursor、Aider、OpenClaw 等)
2. **实现 C2-C5 任务**
3. **创建完整数据集**
4. **实现可视化功能**
5. **编写单元测试**

请参考 [ADD_AGENT.md](docs/ADD_AGENT.md) 和 [ADD_TASK.md](docs/ADD_TASK.md)。

## 📞 联系

- **GitHub Issues**: 报告 Bug 或请求功能
- **Pull Requests**: 提交代码贡献
- **Email**: 技术问题和合作咨询

## 📜 许可证

MIT License - 详见 LICENSE 文件

---

**最后更新**: 2026-02-09

**版本**: 0.1.0-alpha

**状态**: 开发中
