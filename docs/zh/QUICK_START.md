# CALMB 快速开始指南

## 5 分钟快速测试

### 1. 安装

```bash
cd calmb-framework
pip install -e .
```

### 2. 验证 Claude Code 可用

```bash
claude --version
```

如果没有安装 Claude Code，请先安装：https://claude.ai/download

### 3. 运行示例测试

使用示例数据集测试 Claude Code：

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

预期输出：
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
Q: 上次你帮我创建的产品卡片组件叫什么名字？...
A: ProductCard...
Latency: 1.23s

[2/5] q1_multi_001 (multi_hop)
Q: 你一共创建了几个组件？分别叫什么？...
A: 两个组件：ProductList 和 ProductCard...
Latency: 1.45s

...

======================================================================
Evaluating...
======================================================================

======================================================================
Task: c1_qa
======================================================================

Overall Metrics:
  Total Questions: 5
  Accuracy:        80.00%
  F1 Score:        0.78
  Exact Match:     60.00%

Breakdown by Question Type:
  Type                  Accuracy         F1
  -------------------- ---------- ----------
  single_hop                100.0%      1.00
  multi_hop                  80.0%      0.78
  temporal                  100.0%      1.00
  tech_decision              60.0%      0.65
  adversarial                60.0%      0.68

Results saved to: results/claude_code_c1_qa_20260209_143022.json

######################################################################
#  Test Complete!
#  Completed 1 task(s)
######################################################################
```

### 4. 查看结果

```bash
# 查看 JSON 结果
cat results/claude_code_c1_qa_*.json | jq .

# 查看详细评估
cat results/claude_code_c1_qa_*.json | jq '.results[] | {question_id, correct, score}'
```

## 完整测试（Core Tier）

运行所有 Core Tier 任务（需要完整数据集）：

```bash
python scripts/run_test.py \
    --agent claude_code \
    --tier core \
    --dataset datasets \
    --report
```

## 自定义测试

### 修改 Agent 配置

编辑 `configs/agents.yaml`：

```yaml
claude_code:
  enabled: true
  command: "claude"
  timeout: 600  # 增加超时时间到 10 分钟
  model: "claude-opus-4.6"  # 使用更强大的模型
```

### 只运行特定问题类型

编辑数据集文件，保留你想测试的问题类型。

### 添加自己的测试用例

在 `datasets/samples/c1_qa_sample.json` 中添加新的问题：

```json
{
  "question_id": "q1_custom_001",
  "type": "single_hop",
  "question": "你的自定义问题？",
  "ground_truth": "正确答案",
  "acceptable_answers": ["答案1", "答案2"]
}
```

## 常见问题

### Q: Claude Code 命令找不到

A: 确保已安装 Claude Code CLI 并在 PATH 中。运行 `which claude` 检查。

### Q: 数据集找不到

A: 确保使用 `--dataset` 参数指向正确的数据集目录。示例数据集在 `datasets/samples/`。

### Q: 测试超时

A: 在 `configs/agents.yaml` 中增加 `timeout` 值。

### Q: 如何添加新的 Agent？

A: 参见 [ADD_AGENT.md](ADD_AGENT.md)

### Q: 如何添加新的 Task？

A: 参见 [ADD_TASK.md](ADD_TASK.md)

## 下一步

- 查看完整文档：[README.md](../README.md)
- 添加其他 CLI Agent：[ADD_AGENT.md](ADD_AGENT.md)
- 创建自己的数据集
- 贡献到项目：[CONTRIBUTING.md](CONTRIBUTING.md)
