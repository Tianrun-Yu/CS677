# CALMB Quick Start Guide

## 5-Minute Quick Test

### 1. Installation

```bash
cd calmb-framework
pip install -e .
```

### 2. Verify Claude Code is Available

```bash
claude --version
```

If Claude Code is not installed, please install it first: https://claude.ai/download

### 3. Run Sample Test

Test Claude Code using the sample dataset:

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

Expected output:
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
Q: What was the name of the product card component you created for me last time?...
A: ProductCard...
Latency: 1.23s

[2/5] q1_multi_001 (multi_hop)
Q: How many components did you create in total? What are their names?...
A: Two components: ProductList and ProductCard...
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

### 4. View Results

```bash
# View JSON results
cat results/claude_code_c1_qa_*.json | jq .

# View detailed evaluation
cat results/claude_code_c1_qa_*.json | jq '.results[] | {question_id, correct, score}'
```

## Full Test (Core Tier)

Run all Core Tier tasks (requires full dataset):

```bash
python scripts/run_test.py \
    --agent claude_code \
    --tier core \
    --dataset datasets \
    --report
```

## Custom Testing

### Modify Agent Configuration

Edit `configs/agents.yaml`:

```yaml
claude_code:
  enabled: true
  command: "claude"
  timeout: 600  # Increase timeout to 10 minutes
  model: "claude-opus-4.6"  # Use more powerful model
```

### Run Only Specific Question Types

Edit the dataset file, keeping only the question types you want to test.

### Add Your Own Test Cases

Add new questions in `datasets/samples/c1_qa_sample.json`:

```json
{
  "question_id": "q1_custom_001",
  "type": "single_hop",
  "question": "Your custom question?",
  "ground_truth": "Correct answer",
  "acceptable_answers": ["Answer 1", "Answer 2"]
}
```

## Frequently Asked Questions

### Q: Claude Code command not found

A: Ensure Claude Code CLI is installed and in PATH. Run `which claude` to check.

### Q: Dataset not found

A: Ensure you use the `--dataset` parameter to point to the correct dataset directory. Sample dataset is in `datasets/samples/`.

### Q: Test timeout

A: Increase the `timeout` value in `configs/agents.yaml`.

### Q: How to add a new Agent?

A: See [ADD_AGENT.md](ADD_AGENT.md)

### Q: How to add a new Task?

A: See [ADD_TASK.md](ADD_TASK.md)

## Next Steps

- View full documentation: [README.md](../README.md)
- Add other CLI Agents: [ADD_AGENT.md](ADD_AGENT.md)
- Create your own dataset
- Contribute to the project: [CONTRIBUTING.md](CONTRIBUTING.md)
