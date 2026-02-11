# CALMB Framework - CLI Agent Long-Term Memory Benchmark

[中文](#中文说明) | [English](#english)

---

## English

A modular, extensible framework for evaluating long-term memory capabilities of CLI-based AI agents.

### 🎯 Features

- ✅ **Modular Agent Integration**: Easily add new CLI Agents (Claude Code, Cursor, Aider, etc.)
- ✅ **Modular Task System**: Independent task modules, easy to extend and maintain
- ✅ **Human Annotation Support**: Standardized annotation format with import/export
- ✅ **Automated Evaluation**: Built-in metrics (F1, FactScore, ROUGE, etc.)
- ✅ **One-Click Testing**: Simple CLI commands to run complete tests
- ✅ **Result Visualization**: Generate test reports and comparison charts
- ✅ **Memory Injection**: Inject realistic session history for any CLI Agent

### 📁 Project Structure

```
calmb-framework/
├── agents/              # Agent adapters
│   ├── base.py         # Agent base class
│   ├── claude_code.py  # Claude Code adapter
│   ├── memory_injector.py  # Memory injection base
│   └── claude_code_memory.py  # Claude Code memory injector
├── tasks/              # Task modules
│   ├── base.py         # Task base class
│   ├── c1_qa.py        # C1: Code Repository History QA
│   └── ...             # C2-C5, E1-E5 tasks
├── evaluators/         # Evaluators
│   ├── base.py         # Evaluator base class
│   ├── qa_evaluator.py # QA task evaluator
│   └── metrics.py      # Evaluation metrics
├── datasets/           # Datasets
│   ├── samples/        # Sample data
│   └── annotations/    # Human annotations
├── configs/            # Configuration files
│   ├── agents.yaml     # Agent configuration
│   └── tasks.yaml      # Task configuration
├── scripts/            # Utility scripts
│   └── run_test.py     # Main test script
├── results/            # Test results output
└── docs/               # Documentation
```

### 🚀 Quick Start

#### 1. Install Dependencies

```bash
cd calmb-framework
pip install -e .
```

#### 2. Configure Agent

Edit `configs/agents.yaml` to configure the Agent you want to test:

```yaml
claude_code:
  enabled: true
  command: "claude"
  working_dir: "."
  timeout: 300
  create_git_history: true
  create_files: true
```

#### 3. Run Test

```bash
# Run all Core Tier tasks
python scripts/run_test.py --agent claude_code --tier core

# Run specific task
python scripts/run_test.py --agent claude_code --task c1_qa

# Run with result report
python scripts/run_test.py --agent claude_code --tier core --report
```

#### 4. View Results

```bash
# Generate visualization report
python scripts/visualize.py --results results/claude_code_core_*.json

# View latest results
cat results/latest_summary.txt
```

### 📊 Supported Tasks

#### Core Tier (All CLI Agents)

| Task ID | Task Name | Questions | Metrics |
|---------|-----------|-----------|---------|
| C1 | Code Repository History QA | 1000 | F1 Score (7 types) |
| C2 | Project Event Graph Summarization | 100 | FactScore, ROUGE |
| C3 | Tool-Use Memory | 500 | Command/Params/Result F1 |
| C4 | Preference Consistency | 200 | Preference Adherence Rate |
| C5 | Adversarial Memory Probing | 300 | Correct Rejection Rate |

#### Extended Tier (Multi-channel agents only)

| Task ID | Task Name | Questions | Metrics |
|---------|-----------|-----------|---------|
| E1 | Cross-Channel Message Tracking | 200 | Cross-Channel Recognition |
| E2 | Email & Calendar Memory | 150 | Thread Association Accuracy |
| E3 | Multi-Platform Identity Consistency | 100 | Identity Linking Accuracy |
| E4 | Proactive Notification Memory | 100 | Reminder History Accuracy |
| E5 | Cross-Service Data Integration | 150 | Cross-Service Event Correlation |

### 🔧 Extension Guide

#### Add New Agent

1. Create file in `agents/`, inherit `BaseAgent`
2. Implement required interfaces: `execute()`, `get_context()`, etc.
3. Create corresponding `MemoryInjector` if needed
4. Add configuration in `configs/agents.yaml`
5. Register in `scripts/run_test.py`

See: [docs/en/ADD_AGENT.md](docs/en/ADD_AGENT.md)

#### Add New Task

1. Create file in `tasks/`, inherit `BaseTask`
2. Implement `load_questions()`, `format_prompt()`, etc.
3. Create corresponding evaluator in `evaluators/`
4. Prepare dataset JSON
5. Register in `scripts/run_test.py`

See: [docs/en/ADD_TASK.md](docs/en/ADD_TASK.md)

### 📈 Evaluation Metrics

- **F1 Score**: Precision, Recall, F1
- **FactScore**: Decompose summary into atomic facts
- **ROUGE**: ROUGE-1, ROUGE-2, ROUGE-L
- **Custom Metrics**: Causal accuracy, temporal accuracy, preference adherence, hallucination rate

### 🎨 Example Output

```
╔═══════════════════════════════════════════════════════════════╗
║          CALMB Test Results - Claude Code                    ║
╚═══════════════════════════════════════════════════════════════╝

Task: C1 - Code Repository History QA
─────────────────────────────────────────────────────────────
  Single-hop:        F1 = 0.82  (82/100 correct)
  Multi-hop:         F1 = 0.67  (67/100 correct)
  Temporal:          F1 = 0.45  (45/100 correct)
  Tech Decision:     F1 = 0.71  (71/100 correct)
  Dependency:        F1 = 0.58  (58/100 correct)
  Adversarial:       F1 = 0.39  (39/100 correct)
  File History:      F1 = 0.76  (76/100 correct)
─────────────────────────────────────────────────────────────
  Overall:           F1 = 0.63
```

### 📝 Data Format

#### Question Format (JSON)

```json
{
  "question_id": "c1_qa_001",
  "task": "c1_qa",
  "type": "single_hop",
  "context": {
    "project": "react_ecommerce",
    "session_ids": ["s1", "s2", "s3"]
  },
  "question": "What was the name of the ProductCard component you created last time?",
  "ground_truth": "ProductCard",
  "acceptable_answers": ["ProductCard", "ProductCard component"]
}
```

### 🔬 Memory Injection System

CALMB features a unique **Memory Injection** system that allows the same dataset to work across all CLI Agents:

1. **Universal Format**: Session history in agent-agnostic JSON format
2. **Agent-Specific Injectors**: Each agent has a custom injector that converts universal history to its native format
3. **Real Artifacts**: Creates actual code files, Git history, session files, etc.
4. **Reproducible**: Every test starts from the same clean state

Example for Claude Code:
- Creates real source files (e.g., `src/components/ProductCard.tsx`)
- Generates Git commits with proper dates
- Agent reads Git history to answer questions

### 📄 License

MIT License

### 🤝 Contributing

Contributions welcome! Please open an issue or pull request.

### 📮 Contact

- **GitHub Issues**: Report bugs or request features
- **Pull Requests**: Submit code contributions

---

## 中文说明

一个模块化、可扩展的命令行 AI 代理长期记忆评估框架。

### 🎯 特性

- ✅ **模块化 Agent 接入**：轻松添加新的 CLI Agent（Claude Code、Cursor、Aider 等）
- ✅ **模块化 Task 系统**：独立的任务模块，方便扩展和维护
- ✅ **人工标注支持**：标准化的标注格式，支持导入导出
- ✅ **自动化评估**：内置多种评估指标（F1、FactScore、ROUGE 等）
- ✅ **一键测试**：简单的 CLI 命令即可运行完整测试
- ✅ **结果可视化**：生成测试报告和对比图表
- ✅ **记忆注入**：为任何 CLI Agent 注入真实的会话历史

### 🚀 快速开始

#### 1. 安装依赖

```bash
cd calmb-framework
pip install -e .
```

#### 2. 配置 Agent

编辑 `configs/agents.yaml`，配置你要测试的 Agent：

```yaml
claude_code:
  enabled: true
  command: "claude"
  working_dir: "."
  timeout: 300
  create_git_history: true
  create_files: true
```

#### 3. 运行测试

```bash
# 运行所有 Core Tier 任务
python scripts/run_test.py --agent claude_code --tier core

# 运行特定任务
python scripts/run_test.py --agent claude_code --task c1_qa

# 运行并生成报告
python scripts/run_test.py --agent claude_code --tier core --report
```

#### 4. 查看结果

```bash
# 生成可视化报告
python scripts/visualize.py --results results/claude_code_core_*.json

# 查看最新结果
cat results/latest_summary.txt
```

### 📊 支持的任务

#### Core Tier（所有 CLI Agent）

| 任务 ID | 任务名称 | 问题数 | 评估指标 |
|---------|---------|--------|---------|
| C1 | 代码仓库历史问答 | 1000 | F1 Score（7 类） |
| C2 | 项目事件图摘要 | 100 | FactScore, ROUGE |
| C3 | 工具使用记忆 | 500 | 命令/参数/结果 F1 |
| C4 | 用户偏好一致性 | 200 | 偏好遵守率 |
| C5 | 对抗性记忆探测 | 300 | 正确拒绝率、幻觉率 |

#### Extended Tier（仅多通道代理）

| 任务 ID | 任务名称 | 问题数 | 评估指标 |
|---------|---------|--------|---------|
| E1 | 跨通道消息追踪 | 200 | 跨通道识别准确率 |
| E2 | 邮件与日历管理记忆 | 150 | 线程关联准确率 |
| E3 | 多平台身份一致性 | 100 | 身份关联准确率 |
| E4 | 主动通知与提醒记忆 | 100 | 提醒历史准确率 |
| E5 | 跨服务数据整合 | 150 | 跨服务事件关联率 |

### 🔧 扩展指南

#### 添加新的 Agent

1. 在 `agents/` 下创建新文件，继承 `BaseAgent`
2. 实现必需的接口：`execute()`, `get_context()` 等
3. 如需要，创建对应的 `MemoryInjector`
4. 在 `configs/agents.yaml` 中添加配置
5. 在 `scripts/run_test.py` 中注册

详见：[docs/zh/ADD_AGENT.md](docs/zh/ADD_AGENT.md)

#### 添加新的 Task

1. 在 `tasks/` 下创建新文件，继承 `BaseTask`
2. 实现 `load_questions()`, `format_prompt()` 等
3. 在 `evaluators/` 中实现对应的评估器
4. 准备数据集 JSON
5. 在 `scripts/run_test.py` 中注册

详见：[docs/zh/ADD_TASK.md](docs/zh/ADD_TASK.md)

### 🔬 记忆注入系统

CALMB 独有的**记忆注入**系统使同一数据集能在所有 CLI Agent 上运行：

1. **通用格式**：Agent 无关的 JSON 格式会话历史
2. **Agent 专用注入器**：每个 Agent 有自定义注入器，将通用历史转换为原生格式
3. **真实文件**：创建实际的代码文件、Git 历史、会话文件等
4. **可复现**：每次测试从相同的干净状态开始

Claude Code 示例：
- 创建真实源文件（如 `src/components/ProductCard.tsx`）
- 生成带正确日期的 Git commits
- Agent 读取 Git 历史来回答问题

### 📄 许可证

MIT License

### 🤝 贡献

欢迎贡献！请提交 issue 或 pull request。
