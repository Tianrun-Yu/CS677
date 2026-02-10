# CALMB Framework File Index

[中文](#中文说明) | [English](#english)

---

## English

This document lists all files created in the framework and their purposes.

## 📋 File List

### Root Directory Documentation

| File | Type | Purpose |
|------|------|---------|
| `README.md` | Documentation | Main project documentation, feature overview |
| `DEMO.md` | Documentation | Feature demos and usage examples |
| `ARCHITECTURE.md` | Documentation | Architecture overview and design patterns |
| `FRAMEWORK_SUMMARY.md` | Documentation | Framework summary and current status |
| `FILE_INDEX.md` | Documentation | This file, file index |
| `requirements.txt` | Configuration | Python dependency list |
| `setup.py` | Configuration | Installation script |
| `.gitignore` | Configuration | Git ignore rules |

### agents/ - Agent Adapters

| File | Status | Description |
|------|--------|-------------|
| `__init__.py` | ✅ Complete | Module exports |
| `common/base.py` | ✅ Complete | `BaseAgent` abstract base class<br>- `AgentResponse` data structure<br>- `ConversationContext` context management |
| `common/memory_injector.py` | ✅ Complete | Memory injection interface |
| `claude_code/claude_code.py` | ✅ Complete | Claude Code CLI adapter<br>- subprocess calls<br>- Output parsing<br>- Tool call extraction |
| `claude_code/claude_code_memory.py` | ✅ Complete | Claude Code memory injector |

**To be added**:
- `cursor/` - Cursor Agent (directory for future implementation)
- `aider/` - Aider Agent (directory for future implementation)
- `openclaw/` - OpenClaw Agent (directory for future implementation)

### tasks/ - Evaluation Tasks

| File | Status | Description |
|------|--------|-------------|
| `__init__.py` | ✅ Complete | Module exports |
| `base.py` | ✅ Complete | `BaseTask` abstract base class<br>- `Question`, `TestCase` data structures<br>- `TaskTier` enum |
| `c1_qa.py` | ✅ Complete | C1: Code Repository History QA<br>- 7 question types<br>- JSON dataset loading<br>- Prompt formatting |

**To be added**:
- `c2_summary.py` - C2: Project Event Graph Summarization
- `c3_tool.py` - C3: Tool-Use Memory
- `c4_preference.py` - C4: Preference Consistency
- `c5_adversarial.py` - C5: Adversarial Memory Probing
- `e1_channel.py` - E1: Cross-Channel Message Tracking
- `e2_email.py` - E2: Email & Calendar Memory
- `e3_identity.py` - E3: Multi-Platform Identity Consistency
- `e4_notification.py` - E4: Proactive Notification Memory
- `e5_integration.py` - E5: Cross-Service Data Integration

### evaluators/ - Evaluators

| File | Status | Description |
|------|--------|-------------|
| `__init__.py` | ✅ Complete | Module exports |
| `base.py` | ✅ Complete | `BaseEvaluator` abstract base class<br>- `EvaluationResult`, `TaskEvaluationResult`<br>- Result save/load |
| `qa_evaluator.py` | ✅ Complete | QA task evaluator<br>- Exact Match<br>- String Similarity<br>- F1 Score<br>- Breakdown by type |

**To be added**:
- `summary_evaluator.py` - Summary evaluator
- `tool_evaluator.py` - Tool memory evaluator
- `preference_evaluator.py` - Preference evaluator
- `adversarial_evaluator.py` - Adversarial evaluator
- `metrics.py` - Common evaluation metrics

### configs/ - Configuration Files

| File | Status | Description |
|------|--------|-------------|
| `agents.yaml` | ✅ Complete | Agent configuration<br>- Claude Code config example<br>- Other Agent templates (commented) |
| `tasks.yaml` | ✅ Complete | Task configuration<br>- C1-C5 task configs<br>- E1-E5 task configs (partial) |

### datasets/ - Datasets

| File | Status | Description |
|------|--------|-------------|
| `samples/c1_qa_sample.json` | ✅ Complete | C1 task sample dataset<br>- 1 test case<br>- 5 questions (various types) |

**To be added**:
- `samples/c2_summary_sample.json`
- `samples/c3_tool_sample.json`
- `samples/c4_preference_sample.json`
- `samples/c5_adversarial_sample.json`
- `c1_qa.json` - Complete C1 dataset (100+ questions)
- `c2_summary.json` - Complete C2 dataset
- Other complete datasets...

### scripts/ - Utility Scripts

| File | Status | Description |
|------|--------|-------------|
| `run_test.py` | ✅ Complete | Main test script<br>- Command line argument parsing<br>- Agent/Task creation<br>- Test execution loop<br>- Result output and saving |

**To be added**:
- `generate_dataset.py` - Dataset generation
- `visualize.py` - Result visualization
- `compare_agents.py` - Agent comparison
- `export_for_annotation.py` - Export annotation data
- `import_annotations.py` - Import annotation data

### docs/ - Documentation

| File | Status | Description |
|------|--------|-------------|
| `QUICK_START.md` | ✅ Complete | Quick start guide |
| `ADD_AGENT.md` | ✅ Complete | Add new Agent tutorial |
| `ADD_TASK.md` | ✅ Complete | Add new Task tutorial |
| `FRAMEWORK_DESIGN.md` | ✅ Complete | Detailed framework design document |

**To be added**:
- `CONTRIBUTING.md` - Contributing guide
- `API_REFERENCE.md` - API reference documentation
- `FAQ.md` - Frequently asked questions

### results/ - Result Output

This directory is automatically created at runtime, containing:
- `{agent}_{task}_{timestamp}.json` - Evaluation result JSON
- `{agent}_{task}_{timestamp}.html` - HTML report (future)

### tests/ - Unit Tests

**To be added**:
- `test_agents/`
  - `test_base_agent.py`
  - `test_claude_code_agent.py`
- `test_tasks/`
  - `test_base_task.py`
  - `test_c1_qa_task.py`
- `test_evaluators/`
  - `test_base_evaluator.py`
  - `test_qa_evaluator.py`
- `integration/`
  - `test_full_pipeline.py`

## 📊 Statistics

### File Statistics

- **Created files**: 23
- **To be created**: ~30+
- **Total lines (created)**: ~3000+

### Module Completion

| Module | Files | Completion |
|--------|-------|------------|
| agents/ | 3/6 | 50% |
| tasks/ | 3/13 | 23% |
| evaluators/ | 3/8 | 38% |
| configs/ | 2/2 | 100% |
| datasets/ | 1/10 | 10% |
| scripts/ | 1/6 | 17% |
| docs/ | 8/11 | 73% |
| tests/ | 0/10 | 0% |

**Overall Completion**: ~**30%**

## 🔍 File Dependency Relationships

```
run_test.py
├── agents/
│   ├── common/
│   │   ├── base.py
│   │   └── memory_injector.py
│   └── claude_code/
│       ├── claude_code.py (depends on common/base.py)
│       └── claude_code_memory.py (depends on common/memory_injector.py)
├── tasks/
│   ├── base.py
│   └── c1_qa.py (depends on base.py)
└── evaluators/
    ├── base.py
    └── qa_evaluator.py (depends on base.py)

configs/
├── agents.yaml (read by run_test.py)
└── tasks.yaml (read by run_test.py)

datasets/
└── samples/c1_qa_sample.json (read by c1_qa.py)
```

## 📝 File Size Distribution

| File Type | Count | Total Lines (Est.) |
|-----------|-------|-------------------|
| Python (.py) | 9 | ~2000 |
| Markdown (.md) | 9 | ~1500 |
| YAML (.yaml) | 2 | ~100 |
| JSON (.json) | 1 | ~200 |
| Other (.txt, .gitignore) | 2 | ~50 |
| **Total** | **23** | **~3850** |

## 🎯 Next Steps Priority

### High Priority (Core Features)

1. ✅ Complete C2 task implementation (`tasks/c2_summary.py` + evaluator)
2. ✅ Create C2 sample dataset (`datasets/samples/c2_summary_sample.json`)
3. ✅ Implement Cursor Agent (`agents/cursor/`)
4. ✅ Create complete C1 dataset (100+ questions)

### Medium Priority (Enhanced Features)

5. ✅ Implement C3-C5 tasks
6. ✅ Add visualization script (`scripts/visualize.py`)
7. ✅ Write unit tests
8. ✅ Implement data generation script

### Low Priority (Advanced Features)

9. ✅ Implement Extended Tier tasks (E1-E5)
10. ✅ Add OpenClaw Agent
11. ✅ Web UI interface
12. ✅ Distributed testing support

## 🔗 Quick Navigation

- **Get Started**: [QUICK_START.md](docs/QUICK_START.md)
- **Add Agent**: [ADD_AGENT.md](docs/ADD_AGENT.md)
- **Add Task**: [ADD_TASK.md](docs/ADD_TASK.md)
- **View Demo**: [DEMO.md](DEMO.md)
- **Understand Architecture**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **Design Document**: [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md)

---

**Last Updated**: 2026-02-09

**Maintainers**: CALMB Team

---

## 中文说明

本文档列出了框架中所有已创建的文件及其用途。

## 📋 文件清单

### 根目录文档

| 文件 | 类型 | 用途 |
|------|------|------|
| `README.md` | 文档 | 项目主文档,功能概览 |
| `DEMO.md` | 文档 | 功能演示和使用示例 |
| `ARCHITECTURE.md` | 文档 | 架构总览和设计模式 |
| `FRAMEWORK_SUMMARY.md` | 文档 | 框架总结和当前状态 |
| `FILE_INDEX.md` | 文档 | 本文件,文件索引 |
| `requirements.txt` | 配置 | Python 依赖列表 |
| `setup.py` | 配置 | 安装脚本 |
| `.gitignore` | 配置 | Git 忽略规则 |

### agents/ - Agent 适配器

| 文件 | 状态 | 说明 |
|------|------|------|
| `__init__.py` | ✅ 完成 | 模块导出 |
| `common/base.py` | ✅ 完成 | `BaseAgent` 抽象基类<br>- `AgentResponse` 数据结构<br>- `ConversationContext` 上下文管理 |
| `common/memory_injector.py` | ✅ 完成 | 记忆注入接口 |
| `claude_code/claude_code.py` | ✅ 完成 | Claude Code CLI 适配器<br>- subprocess 调用<br>- 输出解析<br>- 工具调用提取 |
| `claude_code/claude_code_memory.py` | ✅ 完成 | Claude Code 记忆注入器 |

**待添加**:
- `cursor/` - Cursor Agent (目录待实现)
- `aider/` - Aider Agent (目录待实现)
- `openclaw/` - OpenClaw Agent (目录待实现)

### tasks/ - 评估任务

| 文件 | 状态 | 说明 |
|------|------|------|
| `__init__.py` | ✅ 完成 | 模块导出 |
| `base.py` | ✅ 完成 | `BaseTask` 抽象基类<br>- `Question`, `TestCase` 数据结构<br>- `TaskTier` 枚举 |
| `c1_qa.py` | ✅ 完成 | C1: 代码仓库历史问答<br>- 7 种问题类型<br>- JSON 数据集加载<br>- 提示词格式化 |

**待添加**:
- `c2_summary.py` - C2: 项目事件图摘要
- `c3_tool.py` - C3: 工具使用记忆
- `c4_preference.py` - C4: 用户偏好一致性
- `c5_adversarial.py` - C5: 对抗性记忆探测
- `e1_channel.py` - E1: 跨通道消息追踪
- `e2_email.py` - E2: 邮件与日历管理记忆
- `e3_identity.py` - E3: 多平台身份一致性
- `e4_notification.py` - E4: 主动通知与提醒记忆
- `e5_integration.py` - E5: 跨服务数据整合

### evaluators/ - 评估器

| 文件 | 状态 | 说明 |
|------|------|------|
| `__init__.py` | ✅ 完成 | 模块导出 |
| `base.py` | ✅ 完成 | `BaseEvaluator` 抽象基类<br>- `EvaluationResult`, `TaskEvaluationResult`<br>- 结果保存/加载 |
| `qa_evaluator.py` | ✅ 完成 | QA 任务评估器<br>- Exact Match<br>- String Similarity<br>- F1 Score<br>- 按类型分解 |

**待添加**:
- `summary_evaluator.py` - 摘要评估器
- `tool_evaluator.py` - 工具记忆评估器
- `preference_evaluator.py` - 偏好评估器
- `adversarial_evaluator.py` - 对抗性评估器
- `metrics.py` - 通用评估指标

### configs/ - 配置文件

| 文件 | 状态 | 说明 |
|------|------|------|
| `agents.yaml` | ✅ 完成 | Agent 配置<br>- Claude Code 配置示例<br>- 其他 Agent 模板 (已注释) |
| `tasks.yaml` | ✅ 完成 | Task 配置<br>- C1-C5 任务配置<br>- E1-E5 任务配置 (部分) |

### datasets/ - 数据集

| 文件 | 状态 | 说明 |
|------|------|------|
| `samples/c1_qa_sample.json` | ✅ 完成 | C1 任务示例数据集<br>- 1 个测试用例<br>- 5 个问题 (各种类型) |

**待添加**:
- `samples/c2_summary_sample.json`
- `samples/c3_tool_sample.json`
- `samples/c4_preference_sample.json`
- `samples/c5_adversarial_sample.json`
- `c1_qa.json` - 完整 C1 数据集 (100+ 问题)
- `c2_summary.json` - 完整 C2 数据集
- 其他完整数据集...

### scripts/ - 实用脚本

| 文件 | 状态 | 说明 |
|------|------|------|
| `run_test.py` | ✅ 完成 | 主测试脚本<br>- 命令行参数解析<br>- Agent/Task 创建<br>- 测试执行循环<br>- 结果输出和保存 |

**待添加**:
- `generate_dataset.py` - 数据集生成
- `visualize.py` - 结果可视化
- `compare_agents.py` - Agent 对比
- `export_for_annotation.py` - 导出标注数据
- `import_annotations.py` - 导入标注数据

### docs/ - 文档

| 文件 | 状态 | 说明 |
|------|------|------|
| `QUICK_START.md` | ✅ 完成 | 快速开始指南 |
| `ADD_AGENT.md` | ✅ 完成 | 添加新 Agent 教程 |
| `ADD_TASK.md` | ✅ 完成 | 添加新 Task 教程 |
| `FRAMEWORK_DESIGN.md` | ✅ 完成 | 框架设计详细文档 |

**待添加**:
- `CONTRIBUTING.md` - 贡献指南
- `API_REFERENCE.md` - API 参考文档
- `FAQ.md` - 常见问题

### results/ - 结果输出

此目录在运行时自动创建,包含:
- `{agent}_{task}_{timestamp}.json` - 评估结果 JSON
- `{agent}_{task}_{timestamp}.html` - HTML 报告 (未来)

### tests/ - 单元测试

**待添加**:
- `test_agents/`
  - `test_base_agent.py`
  - `test_claude_code_agent.py`
- `test_tasks/`
  - `test_base_task.py`
  - `test_c1_qa_task.py`
- `test_evaluators/`
  - `test_base_evaluator.py`
  - `test_qa_evaluator.py`
- `integration/`
  - `test_full_pipeline.py`

## 📊 统计信息

### 文件统计

- **已创建文件**: 23 个
- **待创建文件**: 约 30+ 个
- **总行数 (已创建)**: 约 3000+ 行

### 模块完成度

| 模块 | 文件数 | 完成度 |
|------|--------|--------|
| agents/ | 3/6 | 50% |
| tasks/ | 3/13 | 23% |
| evaluators/ | 3/8 | 38% |
| configs/ | 2/2 | 100% |
| datasets/ | 1/10 | 10% |
| scripts/ | 1/6 | 17% |
| docs/ | 8/11 | 73% |
| tests/ | 0/10 | 0% |

**总体完成度**: 约 **30%**

## 🔍 文件依赖关系

```
run_test.py
├── agents/
│   ├── common/
│   │   ├── base.py
│   │   └── memory_injector.py
│   └── claude_code/
│       ├── claude_code.py (依赖 common/base.py)
│       └── claude_code_memory.py (依赖 common/memory_injector.py)
├── tasks/
│   ├── base.py
│   └── c1_qa.py (依赖 base.py)
└── evaluators/
    ├── base.py
    └── qa_evaluator.py (依赖 base.py)

configs/
├── agents.yaml (被 run_test.py 读取)
└── tasks.yaml (被 run_test.py 读取)

datasets/
└── samples/c1_qa_sample.json (被 c1_qa.py 读取)
```

## 📝 文件大小分布

| 文件类型 | 数量 | 总行数 (估计) |
|---------|------|---------------|
| Python (.py) | 9 | ~2000 |
| Markdown (.md) | 9 | ~1500 |
| YAML (.yaml) | 2 | ~100 |
| JSON (.json) | 1 | ~200 |
| 其他 (.txt, .gitignore) | 2 | ~50 |
| **总计** | **23** | **~3850** |

## 🎯 下一步优先级

### 高优先级 (核心功能)

1. ✅ 完成 C2 任务实现 (`tasks/c2_summary.py` + evaluator)
2. ✅ 创建 C2 示例数据集 (`datasets/samples/c2_summary_sample.json`)
3. ✅ 实现 Cursor Agent (`agents/cursor/`)
4. ✅ 创建完整 C1 数据集 (100+ 问题)

### 中优先级 (增强功能)

5. ✅ 实现 C3-C5 任务
6. ✅ 添加可视化脚本 (`scripts/visualize.py`)
7. ✅ 编写单元测试
8. ✅ 实现数据生成脚本

### 低优先级 (高级功能)

9. ✅ 实现 Extended Tier 任务 (E1-E5)
10. ✅ 添加 OpenClaw Agent
11. ✅ Web UI 界面
12. ✅ 分布式测试支持

## 🔗 快速导航

- **开始使用**: [QUICK_START.md](docs/QUICK_START.md)
- **添加 Agent**: [ADD_AGENT.md](docs/ADD_AGENT.md)
- **添加 Task**: [ADD_TASK.md](docs/ADD_TASK.md)
- **查看演示**: [DEMO.md](DEMO.md)
- **了解架构**: [ARCHITECTURE.md](ARCHITECTURE.md)
- **设计文档**: [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md)

---

**最后更新**: 2026-02-09

**维护者**: CALMB Team
