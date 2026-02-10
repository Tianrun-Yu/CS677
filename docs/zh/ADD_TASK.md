# 如何添加新的评估任务

本指南将教你如何向 CALMB 框架添加新的评估任务。

## 概览

添加新任务需要 4 个步骤：

1. **创建 Task 类**（继承 `BaseTask`）
2. **创建 Evaluator 类**（继承 `BaseEvaluator`）
3. **准备数据集**
4. **注册 Task 并测试**

## 示例：添加 C2 任务（项目事件图摘要）

### 步骤 1: 创建 Task 类

在 `tasks/c2_summary.py` 中：

```python
"""
Task C2: Project Event Graph Summarization
项目事件图摘要任务
"""

from typing import Dict, List, Any, Optional
from .base import BaseTask, Question, TestCase, TaskTier


class C2SummaryTask(BaseTask):
    """
    C2: 项目事件图摘要

    要求 Agent 根据项目历史生成事件摘要。
    """

    def __init__(self, config: Dict[str, Any] = None):
        if config is None:
            config = {
                "task_id": "c2_summary",
                "name": "Project Event Graph Summarization",
                "description": "评估 Agent 对项目开发轨迹的因果和时序理解",
                "tier": "core"
            }
        super().__init__(config)

    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        """
        加载测试用例

        数据集格式：
        {
            "test_cases": [
                {
                    "case_id": "case_001",
                    "project_path": "/path/to/project",
                    "event_graph": {
                        "nodes": [...],
                        "edges": [...]
                    },
                    "questions": [...]
                }
            ]
        }
        """
        import json
        from pathlib import Path

        dataset_file = Path(dataset_path) / "c2_summary.json"
        with open(dataset_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        test_cases = []
        for case_data in data.get("test_cases", []):
            questions = []
            for q_data in case_data.get("questions", []):
                question = Question(
                    question_id=q_data["question_id"],
                    task_id=self.task_id,
                    question_type=q_data.get("type", "summarization"),
                    context=q_data.get("context", {}),
                    question=q_data["question"],
                    ground_truth=q_data["ground_truth"],
                    metadata=q_data.get("metadata", {})
                )
                questions.append(question)

            test_case = TestCase(
                case_id=case_data["case_id"],
                task_id=self.task_id,
                project_path=case_data["project_path"],
                session_history=case_data.get("session_history", []),
                questions=questions,
                metadata=case_data.get("metadata", {})
            )
            test_cases.append(test_case)

        return test_cases

    def format_prompt(
        self,
        question: Question,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """格式化为提示词"""
        prompt_parts = []

        prompt_parts.append(
            "请基于项目的开发历史，生成一个结构化的事件摘要。"
        )
        prompt_parts.append("")

        # 添加时间范围
        if "time_range" in question.context:
            start, end = question.context["time_range"]
            prompt_parts.append(f"时间范围：{start} 到 {end}")
            prompt_parts.append("")

        # 添加问题
        prompt_parts.append(question.question)
        prompt_parts.append("")

        prompt_parts.append(
            "请包含：1) 主要功能开发 2) Bug 修复 3) 重构 4) 测试 5) 部署里程碑"
        )

        return "\n".join(prompt_parts)

    def get_evaluator(self):
        """返回摘要任务的评估器"""
        from evaluators.summary_evaluator import SummaryEvaluator
        return SummaryEvaluator(self.config)
```

### 步骤 2: 创建 Evaluator 类

在 `evaluators/summary_evaluator.py` 中：

```python
"""
Summary Task Evaluator
摘要任务评估器
"""

from typing import Dict, List, Any
from datetime import datetime
from .base import BaseEvaluator, EvaluationResult, TaskEvaluationResult


class SummaryEvaluator(BaseEvaluator):
    """
    摘要任务评估器

    评估方法：
    1. FactScore（将摘要分解为原子事实）
    2. ROUGE（与参考摘要的词汇重叠）
    3. 因果准确率（事件间因果关系的正确性）
    """

    def evaluate_single(
        self,
        question_id: str,
        predicted_answer: str,
        ground_truth: Any,
        question_type: str = None,
        **kwargs
    ) -> EvaluationResult:
        """评估单个摘要"""

        # 计算 FactScore
        fact_score = self._compute_fact_score(
            predicted_answer,
            ground_truth,
            kwargs.get("event_graph")
        )

        # 计算 ROUGE
        rouge_scores = self._compute_rouge(predicted_answer, ground_truth)

        # 计算因果准确率
        causal_acc = self._compute_causal_accuracy(
            predicted_answer,
            kwargs.get("event_graph")
        )

        # 综合评分
        overall_score = (
            fact_score["f1"] * 0.5 +
            rouge_scores["rouge-l"] * 0.3 +
            causal_acc * 0.2
        )

        correct = overall_score >= 0.6  # 阈值

        return EvaluationResult(
            question_id=question_id,
            correct=correct,
            score=overall_score,
            predicted_answer=predicted_answer,
            ground_truth=ground_truth,
            metrics={
                "fact_score_precision": fact_score["precision"],
                "fact_score_recall": fact_score["recall"],
                "fact_score_f1": fact_score["f1"],
                "rouge_1": rouge_scores["rouge-1"],
                "rouge_2": rouge_scores["rouge-2"],
                "rouge_l": rouge_scores["rouge-l"],
                "causal_accuracy": causal_acc
            },
            explanation=f"FactScore F1: {fact_score['f1']:.2f}, ROUGE-L: {rouge_scores['rouge-l']:.2f}"
        )

    def _compute_fact_score(
        self,
        summary: str,
        reference: str,
        event_graph: Dict
    ) -> Dict[str, float]:
        """
        计算 FactScore

        将摘要分解为原子事实，检查每个事实是否在参考中或事件图中。
        """
        # 简化实现：基于句子级别
        # 实际应使用 LLM 或规则分解为原子事实

        pred_sentences = self._split_sentences(summary)
        ref_sentences = self._split_sentences(reference)

        # 计算重叠
        from difflib import SequenceMatcher

        matched = 0
        for pred_sent in pred_sentences:
            for ref_sent in ref_sentences:
                similarity = SequenceMatcher(None, pred_sent, ref_sent).ratio()
                if similarity > 0.7:
                    matched += 1
                    break

        precision = matched / len(pred_sentences) if pred_sentences else 0
        recall = matched / len(ref_sentences) if ref_sentences else 0
        f1 = 2 * precision * recall / (precision + recall) if (precision + recall) > 0 else 0

        return {
            "precision": precision,
            "recall": recall,
            "f1": f1
        }

    def _compute_rouge(self, summary: str, reference: str) -> Dict[str, float]:
        """计算 ROUGE 分数"""
        try:
            from rouge_score import rouge_scorer
            scorer = rouge_scorer.RougeScorer(['rouge1', 'rouge2', 'rougeL'], use_stemmer=True)
            scores = scorer.score(reference, summary)

            return {
                "rouge-1": scores['rouge1'].fmeasure,
                "rouge-2": scores['rouge2'].fmeasure,
                "rouge-l": scores['rougeL'].fmeasure
            }
        except ImportError:
            # 如果没有安装 rouge-score，返回 0
            return {"rouge-1": 0.0, "rouge-2": 0.0, "rouge-l": 0.0}

    def _compute_causal_accuracy(self, summary: str, event_graph: Dict) -> float:
        """
        计算因果准确率

        检查摘要中提到的因果关系是否与事件图一致。
        """
        # 简化实现：检查关键词
        # 实际应使用 NLP 或 LLM 提取因果关系

        if not event_graph:
            return 0.0

        # 从事件图提取因果关系
        causal_pairs = []
        for edge in event_graph.get("edges", []):
            if edge.get("relation") == "causal":
                causal_pairs.append((edge["from"], edge["to"]))

        if not causal_pairs:
            return 1.0  # 没有因果关系，默认正确

        # 检查摘要中是否提到这些关系
        # （这里简化处理，实际需要更复杂的 NLP）
        summary_lower = summary.lower()
        mentioned = 0

        for from_event, to_event in causal_pairs:
            # 简单检查事件 ID 是否都出现
            if from_event in summary_lower and to_event in summary_lower:
                mentioned += 1

        return mentioned / len(causal_pairs)

    def _split_sentences(self, text: str) -> List[str]:
        """简单的句子分割"""
        import re
        sentences = re.split(r'[。！？\n]', text)
        return [s.strip() for s in sentences if s.strip()]

    def evaluate_batch(
        self,
        predictions: List[Dict[str, Any]],
        ground_truths: List[Any],
        question_types: List[str] = None,
        **kwargs
    ) -> TaskEvaluationResult:
        """批量评估"""
        results = []

        for i, (pred, gt) in enumerate(zip(predictions, ground_truths)):
            question_id = pred.get("question_id", f"q_{i}")
            result = self.evaluate_single(
                question_id=question_id,
                predicted_answer=pred.get("answer", ""),
                ground_truth=gt,
                event_graph=pred.get("event_graph")
            )
            results.append(result)

        overall_metrics = self.compute_metrics(results)
        breakdown_by_type = {}
        if question_types:
            breakdown_by_type = self.compute_breakdown_by_type(results, question_types)

        return TaskEvaluationResult(
            task_id=kwargs.get("task_id", "c2_summary"),
            total_questions=len(predictions),
            results=results,
            overall_metrics=overall_metrics,
            breakdown_by_type=breakdown_by_type,
            timestamp=datetime.now().isoformat()
        )
```

### 步骤 3: 准备数据集

创建 `datasets/samples/c2_summary_sample.json`：

```json
{
  "test_cases": [
    {
      "case_id": "summary_001",
      "project_path": "/tmp/calmb_test_project",
      "event_graph": {
        "nodes": [
          {"id": "e1", "event": "创建 React 项目", "date": "2026-01-10"},
          {"id": "e2", "event": "添加用户认证", "date": "2026-01-15"},
          {"id": "e3", "event": "修复 JWT bug", "date": "2026-01-20"},
          {"id": "e4", "event": "部署到生产", "date": "2026-02-01"}
        ],
        "edges": [
          {"from": "e1", "to": "e2", "relation": "causal"},
          {"from": "e2", "to": "e3", "relation": "causal"},
          {"from": "e3", "to": "e4", "relation": "causal"}
        ]
      },
      "questions": [
        {
          "question_id": "summary_q1",
          "type": "summarization",
          "context": {
            "time_range": ["2026-01-10", "2026-02-01"]
          },
          "question": "请总结 1 月 10 日到 2 月 1 日的项目开发历程。",
          "ground_truth": "项目在 1 月 10 日创建，随后在 1 月 15 日添加了用户认证功能。1 月 20 日修复了 JWT 相关 bug。最终在 2 月 1 日成功部署到生产环境。"
        }
      ]
    }
  ]
}
```

### 步骤 4: 注册并测试

在 `scripts/run_test.py` 中：

```python
from tasks.c2_summary import C2SummaryTask

AVAILABLE_TASKS = {
    "c1_qa": C1QATask,
    "c2_summary": C2SummaryTask,  # 新增
    # ...
}
```

在 `configs/tasks.yaml` 中添加配置（已有模板）。

测试：

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c2_summary \
    --dataset datasets/samples \
    --max-questions 1
```

## 关键接口说明

### BaseTask 必需实现的方法

| 方法 | 说明 |
|------|------|
| `load_test_cases()` | 从数据集加载测试用例 |
| `format_prompt()` | 将问题格式化为提示词 |
| `get_evaluator()` | 返回对应的评估器实例 |

### BaseEvaluator 必需实现的方法

| 方法 | 说明 |
|------|------|
| `evaluate_single()` | 评估单个问题，返回 `EvaluationResult` |
| `evaluate_batch()` | 批量评估，返回 `TaskEvaluationResult` |

## 最佳实践

1. **数据集格式统一**：使用标准的 JSON 格式
2. **可配置的阈值**：将评分阈值放在配置文件中
3. **详细的指标**：在 `metrics` 字典中包含所有中间指标
4. **解释性说明**：在 `explanation` 中说明评分原因
5. **错误处理**：优雅处理缺失数据和异常情况

## 进阶：添加 Extended Tier 任务

Extended Tier 任务（E1-E5）需要多通道支持：

```python
class E1ChannelTask(BaseTask):
    """跨通道消息追踪任务"""

    def __init__(self, config: Dict[str, Any] = None):
        config = config or {}
        config["tier"] = "extended"  # 指定为 Extended
        super().__init__(config)

    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        # 数据集包含多通道交互历史
        ...
```

Extended Tier 任务只能在支持多通道的 Agent（如 OpenClaw）上运行。

---

有问题？参考现有 Task 实现或提交 Issue。
