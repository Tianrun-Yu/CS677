# CALMB Framework Architecture Overview

[中文](#中文说明) | [English](#english)

---

## English

## 📐 Design Philosophy

The CALMB framework follows these core design principles:

1. **Modularity**: Agent, Task, and Evaluator layers are completely decoupled
2. **Extensibility**: Easily add new components by inheriting base classes
3. **Standardization**: Unified data formats and interface specifications
4. **Usability**: One-click test execution with simple configuration
5. **Reproducibility**: Standardized evaluation process and result formats

## 🏗️ Three-Layer Architecture

```
┌──────────────────────────────────────────────┐
│         Application Layer (Scripts)          │
│  - run_test.py (Main test script)            │
│  - generate_dataset.py (Data generation)     │
│  - visualize.py (Result visualization)       │
└──────────────┬───────────────────────────────┘
               │
┌──────────────▼───────────────────────────────┐
│           Core Layer (Core Logic)             │
│  ┌──────────┐  ┌──────────┐  ┌─────────────┐│
│  │  Agents  │  │  Tasks   │  │ Evaluators  ││
│  │ Adapters │  │          │  │             ││
│  └──────────┘  └──────────┘  └─────────────┘│
└──────────────┬───────────────────────────────┘
               │
┌──────────────▼───────────────────────────────┐
│           Data Layer (Data Layer)             │
│  - Datasets (Test datasets)                   │
│  - Configs (Configuration files)              │
│  - Results (Evaluation results)               │
└──────────────────────────────────────────────┘
```

## 📦 Directory Structure Details

```
calmb-framework/
│
├── agents/                 # Agent adapter layer
│   ├── __init__.py        # Module exports
│   ├── common/            # Common modules for all agents
│   │   ├── base.py        # BaseAgent abstract base class
│   │   │                  # - Defines unified interface: execute(), get_context(), reset()
│   │   │                  # - AgentResponse data structure
│   │   │                  # - ConversationContext context management
│   │   └── memory_injector.py # Memory injection interface
│   ├── claude_code/       # Claude Code agent implementation
│   │   ├── claude_code.py # Claude Code CLI adapter implementation
│   │   │                  # - subprocess call to claude command
│   │   │                  # - Output parsing, tool call extraction
│   │   └── claude_code_memory.py # Claude Code memory injector
│   ├── cursor/            # Cursor agent (to be implemented)
│   ├── aider/             # Aider agent (to be implemented)
│   └── openclaw/          # OpenClaw agent (to be implemented)
│
├── tasks/                 # Task layer
│   ├── __init__.py
│   ├── base.py            # BaseTask abstract base class
│   │                      # - Defines task interface: load_test_cases(), format_prompt()
│   │                      # - Question, TestCase data structures
│   │                      # - TaskTier enum (Core/Extended)
│   ├── c1_qa.py           # C1: Code Repository History QA task
│   │                      # - 7 question types (single-hop, multi-hop, temporal, etc.)
│   │                      # - JSON dataset loading
│   │                      # - Prompt formatting
│   ├── c2_summary.py      # C2: Project Event Graph Summarization (to be implemented)
│   ├── c3_tool.py         # C3: Tool-Use Memory (to be implemented)
│   ├── c4_preference.py   # C4: Preference Consistency (to be implemented)
│   ├── c5_adversarial.py  # C5: Adversarial Memory Probing (to be implemented)
│   └── [Extended Tier...] # E1-E5 tasks
│
├── evaluators/            # Evaluator layer
│   ├── __init__.py
│   ├── base.py            # BaseEvaluator abstract base class
│   │                      # - EvaluationResult, TaskEvaluationResult structures
│   │                      # - Evaluation interface: evaluate_single(), evaluate_batch()
│   │                      # - Result save/load
│   ├── qa_evaluator.py    # QA task evaluator
│   │                      # - Exact Match
│   │                      # - String Similarity (SequenceMatcher)
│   │                      # - F1 Score (token overlap)
│   │                      # - Results breakdown by question type
│   ├── summary_evaluator.py # Summary task evaluator (example, to be improved)
│   │                      # - FactScore
│   │                      # - ROUGE
│   │                      # - Causal accuracy
│   └── metrics.py         # Common evaluation metrics implementation (to be implemented)
│
├── datasets/              # Datasets
│   ├── samples/           # Sample data (for quick testing)
│   │   ├── c1_qa_sample.json      # C1 task sample data (5 questions)
│   │   └── c2_summary_sample.json # C2 task sample data (to be added)
│   ├── annotations/       # Human annotation data (to be added)
│   └── generated/         # Generated complete test data (to be added)
│
├── configs/               # Configuration files
│   ├── agents.yaml        # Agent configuration
│   │                      # - Command path, timeout, working directory
│   │                      # - Model selection (if applicable)
│   └── tasks.yaml         # Task configuration
│                          # - Task name, description, tier
│                          # - Evaluation threshold
│
├── results/               # Test results output
│   └── [auto-generated]   # agent_task_timestamp.json
│
├── scripts/               # Utility scripts
│   ├── run_test.py        # 🎯 Main test script
│   │                      # - Parse command line arguments
│   │                      # - Create Agent and Task instances
│   │                      # - Run test loop
│   │                      # - Evaluate and output results
│   ├── generate_dataset.py # Dataset generation script (to be implemented)
│   └── visualize.py       # Result visualization script (to be implemented)
│
├── docs/                  # Documentation
│   ├── QUICK_START.md     # Quick start guide
│   ├── ADD_AGENT.md       # Add new Agent tutorial
│   ├── ADD_TASK.md        # Add new Task tutorial
│   ├── FRAMEWORK_DESIGN.md # Framework design document
│   └── CONTRIBUTING.md    # Contributing guide (to be added)
│
├── tests/                 # Unit tests (to be implemented)
│   ├── test_agents/
│   ├── test_tasks/
│   └── test_evaluators/
│
├── README.md              # Main project documentation
├── DEMO.md                # Demo documentation
├── ARCHITECTURE.md        # This file
├── requirements.txt       # Python dependencies
├── setup.py              # Installation script
└── .gitignore            # Git ignore rules (to be added)
```

## 🔄 Data Flow Details

### 1. Initialization Phase

```python
# run_test.py

# 1. Load configuration
runner = TestRunner(config_dir="configs")
agent_configs = load_yaml("configs/agents.yaml")
task_configs = load_yaml("configs/tasks.yaml")

# 2. Create instances
agent = ClaudeCodeAgent(agent_configs["claude_code"])
task = C1QATask(task_configs["c1_qa"])
```

### 2. Data Loading Phase

```python
# 3. Load test cases
test_cases = task.load_test_cases("datasets/samples")
# Returns: List[TestCase]
# TestCase contains:
#   - case_id
#   - project_path
#   - session_history (conversation history)
#   - questions (question list)

# 4. Expand into individual questions
all_questions = []
for test_case in test_cases:
    for question in test_case.questions:
        all_questions.append(question)
```

### 3. Test Execution Phase

```python
# 5. For each question:
predictions = []
for question in all_questions:
    # 5a. Format prompt
    prompt = task.format_prompt(question, context)
    # Example output:
    # "You are an AI programming assistant. Based on previous conversation history and code repository, answer the following question.
    #  Question: What was the name of the product card component you created last time?
    #  Please answer concisely and clearly."

    # 5b. Prepare context
    conv_context = ConversationContext(
        session_id=question.question_id,
        history=[],
        project_path=test_case.project_path
    )

    # 5c. Execute Agent
    response = agent.execute(prompt, conv_context)
    # Returns: AgentResponse
    #   - text: "ProductCard"
    #   - tool_calls: [...]
    #   - latency: 1.23
    #   - ...

    # 5d. Record prediction
    predictions.append({
        "question_id": question.question_id,
        "answer": response.text,
        "acceptable_answers": question.acceptable_answers
    })
```

### 4. Evaluation Phase

```python
# 6. Batch evaluation
evaluator = task.get_evaluator()  # Returns QAEvaluator instance

ground_truths = [q.ground_truth for q in all_questions]
question_types = [q.question_type for q in all_questions]

results = evaluator.evaluate_batch(
    predictions=predictions,
    ground_truths=ground_truths,
    question_types=question_types,
    task_id=task.task_id
)
# Returns: TaskEvaluationResult
#   - overall_metrics: {"accuracy": 0.82, "f1": 0.78, ...}
#   - breakdown_by_type: {"single_hop": {...}, "multi_hop": {...}}
#   - results: [EvaluationResult, ...]
```

### 5. Output Phase

```python
# 7. Print results
print(f"Overall Accuracy: {results.get_accuracy():.2%}")
print(f"F1 Score: {results.get_overall_score():.2%}")

# 8. Save to file
output_path = f"results/{agent.name}_{task.task_id}_{timestamp}.json"
evaluator.save_results(results, output_path)
```

## 🎨 Design Patterns

### 1. Strategy Pattern

**Application**: Agent adapters

Different CLI Agents have different execution strategies, but all are called through the unified `BaseAgent` interface.

```python
# Client code doesn't care about the specific Agent
agent: BaseAgent = create_agent(agent_name)
response = agent.execute(prompt, context)
```

### 2. Template Method Pattern

**Application**: Task loading workflow

```python
class BaseTask:
    def run(self):
        # Template method defines workflow
        test_cases = self.load_test_cases()  # Subclass implementation
        for case in test_cases:
            self.prepare_environment(case)    # Optional override
            results = self.execute(case)
            self.cleanup_environment(case)    # Optional override
        return results
```

### 3. Factory Pattern

**Application**: Agent and Task creation

```python
# In run_test.py
AVAILABLE_AGENTS = {
    "claude_code": ClaudeCodeAgent,
    "cursor": CursorAgent,
    ...
}

def create_agent(name: str) -> BaseAgent:
    agent_class = AVAILABLE_AGENTS[name]
    config = load_config(name)
    return agent_class(config)
```

### 4. Observer Pattern

**Application**: (Future) Real-time result updates

```python
# Can be added in the future
class TestRunner:
    def add_observer(self, observer: ResultObserver):
        self.observers.append(observer)

    def notify_result(self, result: EvaluationResult):
        for observer in self.observers:
            observer.on_result(result)
```

## 🔌 Extension Points

### 1. Adding New Agent

**Steps**:
1. Inherit `BaseAgent`
2. Implement `execute()`, `get_context()`, `reset()`
3. Add configuration in `configs/agents.yaml`
4. Register in `AVAILABLE_AGENTS` in `run_test.py`

**Example**:
```python
class MyAgent(BaseAgent):
    def execute(self, prompt, context):
        # Call your Agent
        result = subprocess.run([...])
        return AgentResponse(text=result.stdout)
```

### 2. Adding New Task

**Steps**:
1. Inherit `BaseTask`
2. Implement `load_test_cases()`, `format_prompt()`, `get_evaluator()`
3. Create corresponding Evaluator (inherit `BaseEvaluator`)
4. Prepare dataset JSON
5. Register in `AVAILABLE_TASKS` in `run_test.py`

### 3. Adding New Evaluation Metrics

**Steps**:
1. Implement metric function in `evaluators/metrics.py`
2. Call it in the corresponding Evaluator
3. Record in `EvaluationResult.metrics`

## 📊 Data Format Specifications

### Question Format

```json
{
  "question_id": "unique identifier",
  "type": "question type (e.g., single_hop)",
  "context": {
    "session_ref": "associated session ID",
    "time_range": ["start time", "end time"]
  },
  "question": "question text",
  "ground_truth": "standard answer",
  "acceptable_answers": ["acceptable answer 1", "answer 2"],
  "metadata": {
    "difficulty": "easy/medium/hard",
    "keywords": ["keyword1", "keyword2"]
  }
}
```

### TestCase Format

```json
{
  "case_id": "unique identifier",
  "project_path": "test project path",
  "session_history": [
    {
      "session_id": "s1",
      "date": "2026-01-10",
      "turns": [
        {"role": "user", "content": "..."},
        {"role": "agent", "content": "...", "tool_calls": [...]}
      ]
    }
  ],
  "questions": [...],
  "metadata": {
    "project_type": "web_frontend",
    "language": "zh-CN"
  }
}
```

### EvaluationResult Format

```json
{
  "question_id": "q1",
  "correct": true,
  "score": 0.95,
  "predicted_answer": "Agent's answer",
  "ground_truth": "standard answer",
  "metrics": {
    "exact_match": 1.0,
    "similarity": 0.95,
    "f1": 0.92
  },
  "explanation": "Exact match"
}
```

## 🧪 Testing Strategy

### Unit Testing

Test each module independently:

```python
# tests/test_agents/test_claude_code.py
def test_claude_code_execute():
    agent = ClaudeCodeAgent(config)
    response = agent.execute("test prompt")
    assert isinstance(response, AgentResponse)
    assert response.text is not None
```

### Integration Testing

End-to-end test of complete workflow:

```python
# tests/integration/test_full_pipeline.py
def test_c1_qa_pipeline():
    runner = TestRunner("configs")
    agent = runner.create_agent("claude_code")
    task = runner.create_task("c1_qa")
    results = runner.run_task(agent, task, "datasets/samples")
    assert results.total_questions > 0
```

## 🚀 Performance Optimization

### 1. Caching

- Agent response caching (to avoid repeated calls during debugging)
- Evaluation result caching (to support incremental testing)

### 2. Parallelization

- Parallel testing of multiple questions (if Agent supports)
- Parallel running of multiple Tasks

### 3. Incremental Testing

```bash
# Only run new questions
python scripts/run_test.py --incremental --since last_run
```

## 📈 Future Roadmap

### Phase 1: Core Features (Current)
- ✅ Basic framework
- ✅ Claude Code adapter
- ✅ C1 QA task
- ⏳ C2-C5 task implementation

### Phase 2: Extended Features
- Add more Agents (Cursor, Aider, OpenClaw)
- Implement Extended Tier tasks (E1-E5)
- HTML report generation
- Result visualization

### Phase 3: Advanced Features
- Automatic data generation (using LLM)
- Distributed testing
- Real-time Agent monitoring
- Web UI interface

## 📝 Contributing Guide

Contributions welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit changes (`git commit -m 'Add amazing feature'`)
4. Push to branch (`git push origin feature/amazing-feature`)
5. Create Pull Request

### Code Standards

- Python 3.9+
- Use `black` for formatting
- Use `flake8` for linting
- Use `mypy` for type checking
- Add unit tests

---

**Last Updated**: 2026-02-09

**Maintainers**: CALMB Team

**License**: MIT

---

## 中文说明

## 📐 设计哲学

CALMB 框架遵循以下核心设计原则:

1. **模块化**: Agent、Task、Evaluator 三层完全解耦
2. **可扩展性**: 通过继承基类轻松添加新组件
3. **标准化**: 统一的数据格式和接口规范
4. **易用性**: 一键运行测试,简单配置
5. **可重现性**: 标准化的评估流程和结果格式

## 🏗️ 三层架构

```
┌──────────────────────────────────────────────┐
│              应用层 (Scripts)                 │
│  - run_test.py (主测试脚本)                   │
│  - generate_dataset.py (数据生成)             │
│  - visualize.py (结果可视化)                  │
└──────────────┬───────────────────────────────┘
               │
┌──────────────▼───────────────────────────────┐
│             核心层 (Core Logic)               │
│  ┌──────────┐  ┌──────────┐  ┌─────────────┐│
│  │  Agents  │  │  Tasks   │  │ Evaluators  ││
│  │  适配器   │  │  任务    │  │  评估器     ││
│  └──────────┘  └──────────┘  └─────────────┘│
└──────────────┬───────────────────────────────┘
               │
┌──────────────▼───────────────────────────────┐
│            数据层 (Data Layer)                │
│  - Datasets (测试数据集)                      │
│  - Configs (配置文件)                         │
│  - Results (评估结果)                         │
└──────────────────────────────────────────────┘
```

## 📦 目录结构详解

```
calmb-framework/
│
├── agents/                 # Agent 适配器层
│   ├── __init__.py        # 模块导出
│   ├── common/            # 所有 Agent 的公共模块
│   │   ├── base.py        # BaseAgent 抽象基类
│   │   │                  # - 定义统一接口: execute(), get_context(), reset()
│   │   │                  # - AgentResponse 数据结构
│   │   │                  # - ConversationContext 上下文管理
│   │   └── memory_injector.py # 记忆注入接口
│   ├── claude_code/       # Claude Code agent 实现
│   │   ├── claude_code.py # Claude Code CLI 适配器实现
│   │   │                  # - 通过 subprocess 调用 claude 命令
│   │   │                  # - 解析输出,提取工具调用
│   │   └── claude_code_memory.py # Claude Code 记忆注入器
│   ├── cursor/            # Cursor agent (待实现)
│   ├── aider/             # Aider agent (待实现)
│   └── openclaw/          # OpenClaw agent (待实现)
│
├── tasks/                 # 任务层
│   ├── __init__.py
│   ├── base.py            # BaseTask 抽象基类
│   │                      # - 定义任务接口: load_test_cases(), format_prompt()
│   │                      # - Question, TestCase 数据结构
│   │                      # - TaskTier 枚举(Core/Extended)
│   ├── c1_qa.py           # C1: 代码仓库历史问答任务
│   │                      # - 7 种问题类型(单跳、多跳、时间等)
│   │                      # - JSON 数据集加载
│   │                      # - 提示词格式化
│   ├── c2_summary.py      # C2: 项目事件图摘要任务(待实现)
│   ├── c3_tool.py         # C3: 工具使用记忆任务(待实现)
│   ├── c4_preference.py   # C4: 用户偏好一致性(待实现)
│   ├── c5_adversarial.py  # C5: 对抗性记忆探测(待实现)
│   └── [Extended Tier...] # E1-E5 任务
│
├── evaluators/            # 评估器层
│   ├── __init__.py
│   ├── base.py            # BaseEvaluator 抽象基类
│   │                      # - EvaluationResult, TaskEvaluationResult 结构
│   │                      # - 评估接口: evaluate_single(), evaluate_batch()
│   │                      # - 结果保存/加载
│   ├── qa_evaluator.py    # QA 任务评估器
│   │                      # - Exact Match
│   │                      # - String Similarity (SequenceMatcher)
│   │                      # - F1 Score (token overlap)
│   │                      # - 按问题类型分解结果
│   ├── summary_evaluator.py # 摘要任务评估器(示例,待完善)
│   │                      # - FactScore
│   │                      # - ROUGE
│   │                      # - 因果准确率
│   └── metrics.py         # 通用评估指标实现(待实现)
│
├── datasets/              # 数据集
│   ├── samples/           # 示例数据(用于快速测试)
│   │   ├── c1_qa_sample.json      # C1 任务示例数据(5 个问题)
│   │   └── c2_summary_sample.json # C2 任务示例数据(待添加)
│   ├── annotations/       # 人工标注数据(待添加)
│   └── generated/         # 生成的完整测试数据(待添加)
│
├── configs/               # 配置文件
│   ├── agents.yaml        # Agent 配置
│   │                      # - 命令路径、超时、工作目录
│   │                      # - 模型选择(如果适用)
│   └── tasks.yaml         # Task 配置
│                          # - 任务名称、描述、层级
│                          # - 评估阈值
│
├── results/               # 测试结果输出
│   └── [自动生成]         # agent_task_timestamp.json
│
├── scripts/               # 实用脚本
│   ├── run_test.py        # 🎯 主测试脚本
│   │                      # - 解析命令行参数
│   │                      # - 创建 Agent 和 Task 实例
│   │                      # - 运行测试循环
│   │                      # - 评估并输出结果
│   ├── generate_dataset.py # 数据集生成脚本(待实现)
│   └── visualize.py       # 结果可视化脚本(待实现)
│
├── docs/                  # 文档
│   ├── QUICK_START.md     # 快速开始指南
│   ├── ADD_AGENT.md       # 添加新 Agent 教程
│   ├── ADD_TASK.md        # 添加新 Task 教程
│   ├── FRAMEWORK_DESIGN.md # 框架设计文档
│   └── CONTRIBUTING.md    # 贡献指南(待添加)
│
├── tests/                 # 单元测试(待实现)
│   ├── test_agents/
│   ├── test_tasks/
│   └── test_evaluators/
│
├── README.md              # 项目主文档
├── DEMO.md                # 演示文档
├── ARCHITECTURE.md        # 本文件
├── requirements.txt       # Python 依赖
├── setup.py              # 安装脚本
└── .gitignore            # Git 忽略规则(待添加)
```

## 🔄 数据流详解

### 1. 初始化阶段

```python
# run_test.py

# 1. 加载配置
runner = TestRunner(config_dir="configs")
agent_configs = load_yaml("configs/agents.yaml")
task_configs = load_yaml("configs/tasks.yaml")

# 2. 创建实例
agent = ClaudeCodeAgent(agent_configs["claude_code"])
task = C1QATask(task_configs["c1_qa"])
```

### 2. 数据加载阶段

```python
# 3. 加载测试用例
test_cases = task.load_test_cases("datasets/samples")
# 返回: List[TestCase]
# TestCase 包含:
#   - case_id
#   - project_path
#   - session_history (对话历史)
#   - questions (问题列表)

# 4. 展开为单个问题
all_questions = []
for test_case in test_cases:
    for question in test_case.questions:
        all_questions.append(question)
```

### 3. 测试执行阶段

```python
# 5. 对每个问题:
predictions = []
for question in all_questions:
    # 5a. 格式化提示词
    prompt = task.format_prompt(question, context)
    # 示例输出:
    # "你是一个 AI 编程助手。请基于之前的对话历史和代码仓库,回答以下问题。
    #  问题:上次你帮我创建的产品卡片组件叫什么名字?
    #  请简洁明确地回答问题。"

    # 5b. 准备上下文
    conv_context = ConversationContext(
        session_id=question.question_id,
        history=[],
        project_path=test_case.project_path
    )

    # 5c. 执行 Agent
    response = agent.execute(prompt, conv_context)
    # 返回: AgentResponse
    #   - text: "ProductCard"
    #   - tool_calls: [...]
    #   - latency: 1.23
    #   - ...

    # 5d. 记录预测
    predictions.append({
        "question_id": question.question_id,
        "answer": response.text,
        "acceptable_answers": question.acceptable_answers
    })
```

### 4. 评估阶段

```python
# 6. 批量评估
evaluator = task.get_evaluator()  # 返回 QAEvaluator 实例

ground_truths = [q.ground_truth for q in all_questions]
question_types = [q.question_type for q in all_questions]

results = evaluator.evaluate_batch(
    predictions=predictions,
    ground_truths=ground_truths,
    question_types=question_types,
    task_id=task.task_id
)
# 返回: TaskEvaluationResult
#   - overall_metrics: {"accuracy": 0.82, "f1": 0.78, ...}
#   - breakdown_by_type: {"single_hop": {...}, "multi_hop": {...}}
#   - results: [EvaluationResult, ...]
```

### 5. 输出阶段

```python
# 7. 打印结果
print(f"Overall Accuracy: {results.get_accuracy():.2%}")
print(f"F1 Score: {results.get_overall_score():.2%}")

# 8. 保存到文件
output_path = f"results/{agent.name}_{task.task_id}_{timestamp}.json"
evaluator.save_results(results, output_path)
```

## 🎨 设计模式

### 1. 策略模式 (Strategy Pattern)

**应用**: Agent 适配器

不同的 CLI Agent 有不同的执行策略,但都通过统一的 `BaseAgent` 接口调用。

```python
# 客户端代码不关心具体是哪个 Agent
agent: BaseAgent = create_agent(agent_name)
response = agent.execute(prompt, context)
```

### 2. 模板方法模式 (Template Method Pattern)

**应用**: Task 加载流程

```python
class BaseTask:
    def run(self):
        # 模板方法定义流程
        test_cases = self.load_test_cases()  # 子类实现
        for case in test_cases:
            self.prepare_environment(case)    # 可选覆盖
            results = self.execute(case)
            self.cleanup_environment(case)    # 可选覆盖
        return results
```

### 3. 工厂模式 (Factory Pattern)

**应用**: Agent 和 Task 创建

```python
# 在 run_test.py 中
AVAILABLE_AGENTS = {
    "claude_code": ClaudeCodeAgent,
    "cursor": CursorAgent,
    ...
}

def create_agent(name: str) -> BaseAgent:
    agent_class = AVAILABLE_AGENTS[name]
    config = load_config(name)
    return agent_class(config)
```

### 4. 观察者模式 (Observer Pattern)

**应用**: (未来) 实时结果更新

```python
# 未来可以添加
class TestRunner:
    def add_observer(self, observer: ResultObserver):
        self.observers.append(observer)

    def notify_result(self, result: EvaluationResult):
        for observer in self.observers:
            observer.on_result(result)
```

## 🔌 扩展点

### 1. 添加新 Agent

**步骤**:
1. 继承 `BaseAgent`
2. 实现 `execute()`, `get_context()`, `reset()`
3. 在 `configs/agents.yaml` 中添加配置
4. 在 `run_test.py` 的 `AVAILABLE_AGENTS` 中注册

**示例**:
```python
class MyAgent(BaseAgent):
    def execute(self, prompt, context):
        # 调用你的 Agent
        result = subprocess.run([...])
        return AgentResponse(text=result.stdout)
```

### 2. 添加新 Task

**步骤**:
1. 继承 `BaseTask`
2. 实现 `load_test_cases()`, `format_prompt()`, `get_evaluator()`
3. 创建对应的 Evaluator (继承 `BaseEvaluator`)
4. 准备数据集 JSON
5. 在 `run_test.py` 的 `AVAILABLE_TASKS` 中注册

### 3. 添加新评估指标

**步骤**:
1. 在 `evaluators/metrics.py` 中实现指标函数
2. 在对应的 Evaluator 中调用
3. 在 `EvaluationResult.metrics` 中记录

## 📊 数据格式规范

### Question 格式

```json
{
  "question_id": "唯一标识",
  "type": "问题类型(如 single_hop)",
  "context": {
    "session_ref": "关联的会话 ID",
    "time_range": ["开始时间", "结束时间"]
  },
  "question": "问题文本",
  "ground_truth": "标准答案",
  "acceptable_answers": ["可接受的答案1", "答案2"],
  "metadata": {
    "difficulty": "easy/medium/hard",
    "keywords": ["关键词1", "关键词2"]
  }
}
```

### TestCase 格式

```json
{
  "case_id": "唯一标识",
  "project_path": "测试项目路径",
  "session_history": [
    {
      "session_id": "s1",
      "date": "2026-01-10",
      "turns": [
        {"role": "user", "content": "..."},
        {"role": "agent", "content": "...", "tool_calls": [...]}
      ]
    }
  ],
  "questions": [...],
  "metadata": {
    "project_type": "web_frontend",
    "language": "zh-CN"
  }
}
```

### EvaluationResult 格式

```json
{
  "question_id": "q1",
  "correct": true,
  "score": 0.95,
  "predicted_answer": "Agent 的回答",
  "ground_truth": "标准答案",
  "metrics": {
    "exact_match": 1.0,
    "similarity": 0.95,
    "f1": 0.92
  },
  "explanation": "Exact match"
}
```

## 🧪 测试策略

### 单元测试

每个模块独立测试:

```python
# tests/test_agents/test_claude_code.py
def test_claude_code_execute():
    agent = ClaudeCodeAgent(config)
    response = agent.execute("test prompt")
    assert isinstance(response, AgentResponse)
    assert response.text is not None
```

### 集成测试

端到端测试完整流程:

```python
# tests/integration/test_full_pipeline.py
def test_c1_qa_pipeline():
    runner = TestRunner("configs")
    agent = runner.create_agent("claude_code")
    task = runner.create_task("c1_qa")
    results = runner.run_task(agent, task, "datasets/samples")
    assert results.total_questions > 0
```

## 🚀 性能优化

### 1. 缓存

- Agent 响应缓存 (用于调试时避免重复调用)
- 评估结果缓存 (支持增量测试)

### 2. 并行化

- 多个问题并行测试 (如果 Agent 支持)
- 多个 Task 并行运行

### 3. 增量测试

```bash
# 只运行新增的问题
python scripts/run_test.py --incremental --since last_run
```

## 📈 未来路线图

### Phase 1: 核心功能 (当前)
- ✅ 基础框架
- ✅ Claude Code 适配器
- ✅ C1 QA 任务
- ⏳ C2-C5 任务实现

### Phase 2: 扩展功能
- 添加更多 Agent (Cursor、Aider、OpenClaw)
- 实现 Extended Tier 任务 (E1-E5)
- HTML 报告生成
- 结果可视化

### Phase 3: 高级功能
- 自动数据生成 (使用 LLM)
- 分布式测试
- 实时 Agent 监控
- Web UI 界面

## 📝 贡献指南

欢迎贡献!请遵循以下步骤:

1. Fork 仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 创建 Pull Request

### 代码规范

- Python 3.9+
- 使用 `black` 格式化
- 使用 `flake8` 检查
- 使用 `mypy` 类型检查
- 添加单元测试

---

**最后更新**: 2026-02-09

**维护者**: CALMB Team

**许可证**: MIT
