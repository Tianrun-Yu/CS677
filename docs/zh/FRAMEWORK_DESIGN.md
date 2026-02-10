# CALMB 框架设计文档

## 架构概览

CALMB (CLI Agent Long-Term Memory Benchmark) 是一个模块化、可扩展的评估框架，用于测试命令行 AI 代理的长期记忆能力。

```
┌─────────────────────────────────────────────────────────────┐
│                     CALMB Framework                         │
└─────────────────────────────────────────────────────────────┘
                              │
        ┌─────────────────────┼─────────────────────┐
        │                     │                     │
   ┌────▼────┐          ┌────▼────┐          ┌────▼────┐
   │ Agents  │          │  Tasks  │          │Evaluators│
   └────┬────┘          └────┬────┘          └────┬────┘
        │                    │                     │
        │                    │                     │
   ┌────▼──────────┐    ┌───▼──────────┐    ┌────▼──────────┐
   │ Claude Code   │    │ C1: Code QA  │    │ QA Evaluator  │
   │ Cursor        │    │ C2: Summary  │    │ Sum Evaluator │
   │ OpenClaw      │    │ C3: Tool Mem │    │ Tool Evaluator│
   │ ...           │    │ C4: Preference│   │ ...           │
   └───────────────┘    │ C5: Adversarial│  └───────────────┘
                        │ E1-E5 (Extended)│
                        └─────────────────┘
                              │
                        ┌─────▼─────┐
                        │ Datasets  │
                        └───────────┘
```

## 核心组件

### 1. Agent 适配器层

**职责**：统一不同 CLI Agent 的接口

**核心接口**：`BaseAgent`

```python
class BaseAgent(ABC):
    @abstractmethod
    def execute(prompt: str, context: ConversationContext) -> AgentResponse
    @abstractmethod
    def get_context() -> Dict[str, Any]
    @abstractmethod
    def reset()
```

**设计原则**：
- **统一抽象**：所有 Agent 通过相同的接口调用
- **灵活配置**：通过 YAML 配置文件管理 Agent 参数
- **错误处理**：统一的异常处理和超时机制
- **元数据收集**：记录延迟、token 使用等性能指标

### 2. Task 任务层

**职责**：定义评估任务的结构和行为

**核心接口**：`BaseTask`

```python
class BaseTask(ABC):
    @abstractmethod
    def load_test_cases(dataset_path: str) -> List[TestCase]
    @abstractmethod
    def format_prompt(question: Question, context: Dict) -> str
    @abstractmethod
    def get_evaluator() -> BaseEvaluator
```

**数据结构**：
- `Question`：单个问题
- `TestCase`：包含项目上下文和问题列表的完整测试用例
- `TaskTier`：Core 或 Extended 层级

**设计原则**：
- **独立性**：每个任务是独立的模块
- **可复用**：提示词格式化可被子类覆盖
- **标准化**：统一的数据格式（JSON）

### 3. Evaluator 评估器层

**职责**：评估 Agent 的回答质量

**核心接口**：`BaseEvaluator`

```python
class BaseEvaluator(ABC):
    @abstractmethod
    def evaluate_single(question_id, predicted_answer, ground_truth) -> EvaluationResult
    @abstractmethod
    def evaluate_batch(predictions, ground_truths) -> TaskEvaluationResult
```

**评估指标**：
- **基础指标**：Accuracy, F1 Score
- **QA 专用**：Exact Match, String Similarity
- **摘要专用**：FactScore, ROUGE, 因果准确率
- **自定义指标**：按任务需求扩展

**设计原则**：
- **可组合**：多个指标可以组合使用
- **可解释**：提供详细的评估说明
- **可扩展**：支持添加新的评估指标

### 4. Dataset 数据层

**职责**：提供标准化的测试数据

**格式**：JSON

**结构**：
```json
{
  "test_cases": [
    {
      "case_id": "...",
      "project_path": "...",
      "session_history": [...],
      "questions": [...]
    }
  ]
}
```

**设计原则**：
- **版本控制**：数据集包含版本号
- **人工标注**：支持多个可接受答案
- **元数据丰富**：包含难度、类型等信息

## 数据流

### 完整评估流程

```
1. 用户运行命令
   python scripts/run_test.py --agent claude_code --task c1_qa

2. TestRunner 初始化
   - 加载配置文件 (configs/*.yaml)
   - 创建 Agent 实例 (agents/claude_code/claude_code.py)
   - 创建 Task 实例 (tasks/c1_qa.py)

3. Task 加载数据集
   - 读取 datasets/c1_qa.json
   - 解析为 TestCase 对象列表

4. 对每个问题：
   a. Task.format_prompt(question) → 生成提示词
   b. Agent.execute(prompt, context) → 获取 Agent 回复
   c. 记录预测结果

5. 批量评估
   - Task.get_evaluator() → 获取评估器
   - Evaluator.evaluate_batch(predictions, ground_truths) → 评估
   - 生成 TaskEvaluationResult

6. 输出结果
   - 打印到控制台
   - 保存为 JSON (results/*.json)
   - (可选) 生成 HTML 报告
```

### 并发与性能

- **批量执行**：支持批量发送问题到 Agent（如果 Agent 支持）
- **结果缓存**：评估结果可以缓存和复用
- **增量测试**：支持只运行部分问题（`--max-questions`）

## 扩展点

### 1. 添加新 Agent

**步骤**：
1. 创建 `agents/your_agent.py`，继承 `BaseAgent`
2. 在 `configs/agents.yaml` 中添加配置
3. 在 `scripts/run_test.py` 中注册

**灵活性**：
- Agent 可以有自定义配置项
- Agent 可以选择性实现高级功能（会话保存、批量执行等）

### 2. 添加新 Task

**步骤**：
1. 创建 `tasks/your_task.py`，继承 `BaseTask`
2. 创建 `evaluators/your_evaluator.py`，继承 `BaseEvaluator`
3. 准备数据集 `datasets/your_task.json`
4. 在 `scripts/run_test.py` 中注册

**灵活性**：
- Task 可以定义自己的问题类型
- Task 可以自定义提示词格式
- Evaluator 可以使用多种评估指标

### 3. 添加新评估指标

**步骤**：
1. 在 `evaluators/metrics.py` 中实现指标函数
2. 在对应的 Evaluator 中调用

**内置指标**：
- `compute_f1(pred, gt)` - F1 分数
- `compute_rouge(summary, reference)` - ROUGE 分数
- `compute_fact_score(summary, facts)` - FactScore

## 配置系统

### 两层配置

1. **Agent 配置** (`configs/agents.yaml`)
   - 命令、超时、工作目录等
   - 每个 Agent 的特殊参数

2. **Task 配置** (`configs/tasks.yaml`)
   - 任务名称、描述、层级
   - 评估阈值等

### 环境变量支持

配置文件支持环境变量：

```yaml
claude_code:
  api_key: "${CLAUDE_API_KEY}"
```

## 结果格式

### JSON 结果文件

```json
{
  "task_id": "c1_qa",
  "timestamp": "2026-02-09T14:30:22Z",
  "total_questions": 100,
  "overall_metrics": {
    "accuracy": 0.82,
    "f1": 0.78,
    "exact_match": 0.65
  },
  "breakdown_by_type": {
    "single_hop": {"accuracy": 0.95, "f1": 0.93},
    "multi_hop": {"accuracy": 0.72, "f1": 0.68},
    ...
  },
  "results": [
    {
      "question_id": "q1",
      "correct": true,
      "score": 0.95,
      "predicted_answer": "...",
      "ground_truth": "...",
      "metrics": {...},
      "explanation": "..."
    },
    ...
  ]
}
```

### 可视化（未来）

- HTML 报告（表格、图表）
- 跨 Agent 对比
- 性能趋势分析

## 测试与质量保证

### 单元测试

每个模块应有对应的单元测试：

```
tests/
├── test_agents/
│   ├── test_base_agent.py
│   └── test_claude_code_agent.py
├── test_tasks/
│   ├── test_base_task.py
│   └── test_c1_qa_task.py
└── test_evaluators/
    ├── test_base_evaluator.py
    └── test_qa_evaluator.py
```

### 集成测试

端到端测试：

```bash
pytest tests/integration/test_full_pipeline.py
```

### 代码质量

- **Linting**: `flake8`
- **Type Checking**: `mypy`
- **Formatting**: `black`

## 最佳实践

### 1. Agent 开发

- ✅ 详细的错误信息
- ✅ 超时保护
- ✅ 日志记录（可选）
- ✅ 优雅降级

### 2. Task 开发

- ✅ 标准化数据格式
- ✅ 清晰的提示词模板
- ✅ 丰富的元数据

### 3. Evaluator 开发

- ✅ 多种评估指标
- ✅ 可解释的评分
- ✅ 按类型分解结果

### 4. 数据集创建

- ✅ 多样化的问题类型
- ✅ 难度分级
- ✅ 人工标注验证

## 性能优化

### 缓存策略

- Agent 响应缓存（用于调试）
- 评估结果缓存

### 并行化

- 多个问题可以并行测试（如果 Agent 支持）
- 多个 Task 可以并行运行

### 增量测试

```bash
# 只运行前 10 个问题
python scripts/run_test.py --max-questions 10

# 只运行特定问题类型
# (需要在数据集中过滤)
```

## 未来扩展

### 1. 实时 Agent 支持

支持需要持续运行的 Agent（如 OpenClaw Gateway）

### 2. 分布式测试

在多台机器上并行运行测试

### 3. 自动数据生成

使用 LLM 生成测试用例

### 4. 交互式 UI

Web 界面浏览结果和管理测试

---

## 附录：关键类图

```
BaseAgent
├── execute(prompt, context) → AgentResponse
├── get_context() → Dict
├── reset()
└── supports_multi_channel() → bool

BaseTask
├── load_test_cases(path) → List[TestCase]
├── format_prompt(question) → str
├── get_evaluator() → BaseEvaluator
└── get_question_types() → List[str]

BaseEvaluator
├── evaluate_single(...) → EvaluationResult
├── evaluate_batch(...) → TaskEvaluationResult
└── compute_metrics(results) → Dict[str, float]
```

---

有问题？查看源码或提交 Issue。
