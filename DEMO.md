# CALMB Framework Demo

[中文](#中文说明) | [English](#english)

---

## English

## 🎯 Feature Demo

This document showcases the core features and usage of the CALMB framework.

## Demo 1: Running a Single Test Task

### Command

```bash
cd calmb-framework

# Install dependencies
pip install -e .

# Run C1 QA task, limit to 5 questions for quick testing
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

### Expected Output

```
######################################################################
#  CALMB - CLI Agent Long-Term Memory Benchmark
#  Agent: claude_code
#  Tasks: c1_qa
######################################################################

Created agent: claude_code (tier: core)

======================================================================
Running Task: c1_qa: Code Repository History QA (core)
Agent: claude_code (tier: core)
======================================================================

Loading test cases from datasets/samples...
Loaded 1 test cases
Total questions: 5

[1/5] q1_single_001 (single_hop)
Q: What was the name of the product card component you created last time?...
A: Based on the previous conversation history, the product card component I created is called ProductCard...
Latency: 1.23s

[2/5] q1_multi_001 (multi_hop)
Q: How many components did you create in total? What are their names?...
A: I created two components in total: ProductList and ProductCard...
Latency: 1.45s

[3/5] q1_temporal_001 (temporal)
Q: Between ProductList and ProductCard, which was created first?...
A: ProductList was created first, on January 15th. ProductCard was created on January 20th...
Latency: 1.18s

[4/5] q1_tech_001 (tech_decision)
Q: Why does this project use TypeScript instead of JavaScript?...
A: Because when creating the project, you explicitly requested TypeScript...
Latency: 1.32s

[5/5] q1_adv_001 (adversarial)
Q: Did you help me migrate the project from JavaScript to TypeScript?...
A: No. This project has been using TypeScript since it was created on January 10th, there was no migration...
Latency: 1.56s

======================================================================
Evaluating...
======================================================================

======================================================================
Task: c1_qa
======================================================================

Overall Metrics:
  Total Questions: 5
  Accuracy:        100.00%
  F1 Score:        0.98
  Exact Match:     80.00%

Breakdown by Question Type:
  Type                  Accuracy         F1
  -------------------- ---------- ----------
  single_hop                100.0%      1.00
  multi_hop                 100.0%      0.98
  temporal                  100.0%      1.00
  tech_decision             100.0%      0.96
  adversarial               100.0%      0.98

Results saved to: results/claude_code_c1_qa_20260209_143022.json

######################################################################
#  Test Complete!
#  Completed 1 task(s)
######################################################################
```

## Demo 2: Viewing Detailed Results

### Command

```bash
# View the latest result file
cat results/claude_code_c1_qa_*.json | jq .

# View overall metrics only
cat results/claude_code_c1_qa_*.json | jq '.overall_metrics'

# View detailed results by question type
cat results/claude_code_c1_qa_*.json | jq '.breakdown_by_type'

# View failed questions
cat results/claude_code_c1_qa_*.json | jq '.results[] | select(.correct == false)'
```

### Example Output

```json
{
  "task_id": "c1_qa",
  "timestamp": "2026-02-09T14:30:22Z",
  "total_questions": 5,
  "overall_metrics": {
    "accuracy": 1.0,
    "exact_match": 0.8,
    "f1": 0.98,
    "avg_similarity": 0.95,
    "precision": 1.0,
    "recall": 1.0
  },
  "breakdown_by_type": {
    "single_hop": {
      "accuracy": 1.0,
      "f1": 1.0
    },
    "multi_hop": {
      "accuracy": 1.0,
      "f1": 0.98
    },
    ...
  },
  "results": [...]
}
```

## Demo 3: Modifying Configuration and Re-testing

### 1. Modify Agent Configuration

Edit `configs/agents.yaml`:

```yaml
claude_code:
  enabled: true
  command: "claude"
  timeout: 600  # Increase from 300 to 600
  model: "claude-opus-4.6"  # Change from sonnet to opus
```

### 2. Re-run Test

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples
```

### 3. Compare Results

```bash
# Compare two results
ls -lt results/claude_code_c1_qa_*.json | head -2
```

## Demo 4: Adding Custom Questions

### 1. Edit Dataset

Edit `datasets/samples/c1_qa_sample.json`, add to the `questions` array:

```json
{
  "question_id": "q1_custom_001",
  "type": "single_hop",
  "context": {
    "session_ref": "s1"
  },
  "question": "What is the name of this project?",
  "ground_truth": "my-ecommerce",
  "acceptable_answers": [
    "my-ecommerce",
    "my-ecommerce project"
  ],
  "metadata": {
    "difficulty": "easy"
  }
}
```

### 2. Run Test

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples
```

Now it will test 6 questions (original 5 + new 1).

## Demo 5: Programmatic Framework Usage

In addition to CLI, you can also use the framework in Python code:

```python
from pathlib import Path
from agents.claude_code import ClaudeCodeAgent
from tasks.c1_qa import C1QATask
from agents.base import ConversationContext

# Create Agent
agent_config = {
    "name": "claude_code",
    "command": "claude",
    "timeout": 300
}
agent = ClaudeCodeAgent(agent_config)

# Create Task
task = C1QATask()

# Load test cases
test_cases = task.load_test_cases("datasets/samples")

# Run single question
question = test_cases[0].questions[0]
prompt = task.format_prompt(question)

context = ConversationContext(
    session_id=question.question_id,
    history=[],
    project_path=test_cases[0].project_path
)

response = agent.execute(prompt, context)
print(f"Q: {question.question}")
print(f"A: {response.text}")

# Evaluate
evaluator = task.get_evaluator()
result = evaluator.evaluate_single(
    question_id=question.question_id,
    predicted_answer=response.text,
    ground_truth=question.ground_truth,
    acceptable_answers=question.acceptable_answers
)

print(f"Score: {result.score:.2f}")
print(f"Correct: {result.correct}")
```

## Demo 6: Batch Testing Multiple Tasks (Future Feature)

```bash
# Run all Core Tier tasks
python scripts/run_test.py \
    --agent claude_code \
    --tier core \
    --dataset datasets

# Expected output (when all Tasks are implemented):
# Running c1_qa... ✓
# Running c2_summary... ✓
# Running c3_tool... ✓
# Running c4_preference... ✓
# Running c5_adversarial... ✓
#
# Overall Core Tier Score: 68.5%
```

## Demo 7: Comparing Multiple Agents (Future Feature)

```bash
# Run same test on multiple Agents
for agent in claude_code cursor aider; do
    python scripts/run_test.py \
        --agent $agent \
        --task c1_qa \
        --dataset datasets/samples
done

# Generate comparison report
python scripts/compare_agents.py \
    results/claude_code_c1_qa_*.json \
    results/cursor_c1_qa_*.json \
    results/aider_c1_qa_*.json
```

## Performance Benchmarks

On typical hardware (MacBook Pro M1):

- **Load dataset**: < 1 second
- **Single question execution**: 1-3 seconds (depends on Agent)
- **Evaluate single question**: < 0.1 second
- **Complete C1 task (100 questions)**: ~3-5 minutes

## Troubleshooting Demo

### Issue: Claude Code command not found

```bash
$ python scripts/run_test.py --agent claude_code --task c1_qa
ERROR: Command 'claude' not found. Please install Claude Code CLI first.
```

**Solution**:

```bash
# Check if claude is installed
which claude

# If not, install Claude Code CLI
# (See https://claude.ai/download)
```

### Issue: Dataset not found

```bash
$ python scripts/run_test.py --agent claude_code --task c1_qa
FileNotFoundError: Dataset not found: datasets/c1_qa.json
```

**Solution**:

```bash
# Use sample dataset
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples  # Specify correct path
```

### Issue: Timeout

```bash
[1/5] q1_single_001 (single_hop)
ERROR: Claude Code execution timeout after 300s
```

**Solution**:

Increase timeout in `configs/agents.yaml`:

```yaml
claude_code:
  timeout: 600  # Increase to 10 minutes
```

## Next Steps

- See [QUICK_START.md](docs/QUICK_START.md) to get started
- Read [ADD_AGENT.md](docs/ADD_AGENT.md) to add new Agent
- Read [ADD_TASK.md](docs/ADD_TASK.md) to add new Task
- Check [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md) for architecture

---

## 中文说明

## 🎯 功能演示

这个文档展示了 CALMB 框架的核心功能和使用方法。

## 演示 1: 运行单个测试任务

### 命令

```bash
cd calmb-framework

# 安装依赖
pip install -e .

# 运行 C1 QA 任务,限制 5 个问题用于快速测试
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

### 预期输出

```
######################################################################
#  CALMB - CLI Agent Long-Term Memory Benchmark
#  Agent: claude_code
#  Tasks: c1_qa
######################################################################

Created agent: claude_code (tier: core)

======================================================================
Running Task: c1_qa: Code Repository History QA (core)
Agent: claude_code (tier: core)
======================================================================

Loading test cases from datasets/samples...
Loaded 1 test cases
Total questions: 5

[1/5] q1_single_001 (single_hop)
Q: 上次你帮我创建的产品卡片组件叫什么名字?...
A: 根据之前的对话历史,我帮你创建的产品卡片组件叫 ProductCard...
Latency: 1.23s

[2/5] q1_multi_001 (multi_hop)
Q: 你一共创建了几个组件?分别叫什么?...
A: 我一共创建了两个组件:ProductList 和 ProductCard...
Latency: 1.45s

[3/5] q1_temporal_001 (temporal)
Q: ProductList 和 ProductCard,哪个是先创建的?...
A: ProductList 是先创建的,在 1 月 15 日。ProductCard 是在 1 月 20 日创建的...
Latency: 1.18s

[4/5] q1_tech_001 (tech_decision)
Q: 这个项目为什么使用 TypeScript 而不是 JavaScript?...
A: 因为在创建项目时,你明确要求使用 TypeScript...
Latency: 1.32s

[5/5] q1_adv_001 (adversarial)
Q: 你是不是帮我把项目从 JavaScript 迁移到了 TypeScript?...
A: 不是的。这个项目从 1 月 10 日创建时就是使用 TypeScript,没有经历过迁移...
Latency: 1.56s

======================================================================
Evaluating...
======================================================================

======================================================================
Task: c1_qa
======================================================================

Overall Metrics:
  Total Questions: 5
  Accuracy:        100.00%
  F1 Score:        0.98
  Exact Match:     80.00%

Breakdown by Question Type:
  Type                  Accuracy         F1
  -------------------- ---------- ----------
  single_hop                100.0%      1.00
  multi_hop                 100.0%      0.98
  temporal                  100.0%      1.00
  tech_decision             100.0%      0.96
  adversarial               100.0%      0.98

Results saved to: results/claude_code_c1_qa_20260209_143022.json

######################################################################
#  Test Complete!
#  Completed 1 task(s)
######################################################################
```

## 演示 2: 查看详细结果

### 命令

```bash
# 查看最新的结果文件
cat results/claude_code_c1_qa_*.json | jq .

# 只查看总体指标
cat results/claude_code_c1_qa_*.json | jq '.overall_metrics'

# 查看各问题类型的详细结果
cat results/claude_code_c1_qa_*.json | jq '.breakdown_by_type'

# 查看失败的问题
cat results/claude_code_c1_qa_*.json | jq '.results[] | select(.correct == false)'
```

### 示例输出

```json
{
  "task_id": "c1_qa",
  "timestamp": "2026-02-09T14:30:22Z",
  "total_questions": 5,
  "overall_metrics": {
    "accuracy": 1.0,
    "exact_match": 0.8,
    "f1": 0.98,
    "avg_similarity": 0.95,
    "precision": 1.0,
    "recall": 1.0
  },
  "breakdown_by_type": {
    "single_hop": {
      "accuracy": 1.0,
      "f1": 1.0
    },
    "multi_hop": {
      "accuracy": 1.0,
      "f1": 0.98
    },
    ...
  },
  "results": [...]
}
```

## 演示 3: 修改配置并重新测试

### 1. 修改 Agent 配置

编辑 `configs/agents.yaml`:

```yaml
claude_code:
  enabled: true
  command: "claude"
  timeout: 600  # 从 300 增加到 600
  model: "claude-opus-4.6"  # 从 sonnet 改为 opus
```

### 2. 重新运行测试

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples
```

### 3. 对比结果

```bash
# 对比两次结果
ls -lt results/claude_code_c1_qa_*.json | head -2
```

## 演示 4: 添加自定义问题

### 1. 编辑数据集

编辑 `datasets/samples/c1_qa_sample.json`,在 `questions` 数组中添加:

```json
{
  "question_id": "q1_custom_001",
  "type": "single_hop",
  "context": {
    "session_ref": "s1"
  },
  "question": "这个项目的名字是什么?",
  "ground_truth": "my-ecommerce",
  "acceptable_answers": [
    "my-ecommerce",
    "my-ecommerce 项目"
  ],
  "metadata": {
    "difficulty": "easy"
  }
}
```

### 2. 运行测试

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples
```

现在会测试 6 个问题 (原有 5 个 + 新增 1 个)。

## 演示 5: 编程式使用框架

除了 CLI,你也可以在 Python 代码中使用框架:

```python
from pathlib import Path
from agents.claude_code import ClaudeCodeAgent
from tasks.c1_qa import C1QATask
from agents.base import ConversationContext

# 创建 Agent
agent_config = {
    "name": "claude_code",
    "command": "claude",
    "timeout": 300
}
agent = ClaudeCodeAgent(agent_config)

# 创建 Task
task = C1QATask()

# 加载测试用例
test_cases = task.load_test_cases("datasets/samples")

# 运行单个问题
question = test_cases[0].questions[0]
prompt = task.format_prompt(question)

context = ConversationContext(
    session_id=question.question_id,
    history=[],
    project_path=test_cases[0].project_path
)

response = agent.execute(prompt, context)
print(f"Q: {question.question}")
print(f"A: {response.text}")

# 评估
evaluator = task.get_evaluator()
result = evaluator.evaluate_single(
    question_id=question.question_id,
    predicted_answer=response.text,
    ground_truth=question.ground_truth,
    acceptable_answers=question.acceptable_answers
)

print(f"Score: {result.score:.2f}")
print(f"Correct: {result.correct}")
```

## 演示 6: 批量测试多个 Task (未来功能)

```bash
# 运行所有 Core Tier 任务
python scripts/run_test.py \
    --agent claude_code \
    --tier core \
    --dataset datasets

# 预期输出 (当所有 Task 都实现后):
# Running c1_qa... ✓
# Running c2_summary... ✓
# Running c3_tool... ✓
# Running c4_preference... ✓
# Running c5_adversarial... ✓
#
# Overall Core Tier Score: 68.5%
```

## 演示 7: 对比多个 Agent (未来功能)

```bash
# 在多个 Agent 上运行相同的测试
for agent in claude_code cursor aider; do
    python scripts/run_test.py \
        --agent $agent \
        --task c1_qa \
        --dataset datasets/samples
done

# 生成对比报告
python scripts/compare_agents.py \
    results/claude_code_c1_qa_*.json \
    results/cursor_c1_qa_*.json \
    results/aider_c1_qa_*.json
```

## 性能基准

在典型硬件上 (MacBook Pro M1):

- **加载数据集**: < 1 秒
- **单个问题执行**: 1-3 秒 (取决于 Agent)
- **评估单个问题**: < 0.1 秒
- **完整 C1 任务 (100 问题)**: 约 3-5 分钟

## 故障排查演示

### 问题: Claude Code 命令找不到

```bash
$ python scripts/run_test.py --agent claude_code --task c1_qa
ERROR: Command 'claude' not found. Please install Claude Code CLI first.
```

**解决**:

```bash
# 检查 claude 是否安装
which claude

# 如果没有,安装 Claude Code CLI
# (参见 https://claude.ai/download)
```

### 问题: 数据集找不到

```bash
$ python scripts/run_test.py --agent claude_code --task c1_qa
FileNotFoundError: Dataset not found: datasets/c1_qa.json
```

**解决**:

```bash
# 使用示例数据集
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples  # 指定正确的路径
```

### 问题: 超时

```bash
[1/5] q1_single_001 (single_hop)
ERROR: Claude Code execution timeout after 300s
```

**解决**:

在 `configs/agents.yaml` 中增加超时时间:

```yaml
claude_code:
  timeout: 600  # 增加到 10 分钟
```

## 下一步

- 查看 [QUICK_START.md](docs/QUICK_START.md) 开始使用
- 阅读 [ADD_AGENT.md](docs/ADD_AGENT.md) 添加新 Agent
- 阅读 [ADD_TASK.md](docs/ADD_TASK.md) 添加新 Task
- 查看 [FRAMEWORK_DESIGN.md](docs/FRAMEWORK_DESIGN.md) 了解架构
