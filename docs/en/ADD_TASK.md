# How to Add a New Evaluation Task

This guide will teach you how to add new evaluation tasks to the CALMB framework.

## Overview

Adding a new task requires 4 steps:

1. **Create a Task Class** (inheriting from `BaseTask`)
2. **Create an Evaluator Class** (inheriting from `BaseEvaluator`)
3. **Prepare the Dataset**
4. **Register the Task and Test**

## Example: Adding C2 Task (Project Event Graph Summarization)

### Step 1: Create Task Class

In `tasks/c2_summary.py`:

```python
"""
Task C2: Project Event Graph Summarization
"""

from typing import Dict, List, Any, Optional
from .base import BaseTask, Question, TestCase, TaskTier


class C2SummaryTask(BaseTask):
    """
    C2: Project Event Graph Summarization

    Requires the Agent to generate event summaries based on project history.
    """

    def __init__(self, config: Dict[str, Any] = None):
        if config is None:
            config = {
                "task_id": "c2_summary",
                "name": "Project Event Graph Summarization",
                "description": "Evaluate Agent's understanding of causal and temporal relationships in project development trajectory",
                "tier": "core"
            }
        super().__init__(config)

    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        """
        Load test cases

        Dataset format:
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
        """Format as prompt"""
        prompt_parts = []

        prompt_parts.append(
            "Based on the project's development history, please generate a structured event summary."
        )
        prompt_parts.append("")

        # Add time range
        if "time_range" in question.context:
            start, end = question.context["time_range"]
            prompt_parts.append(f"Time range: {start} to {end}")
            prompt_parts.append("")

        # Add question
        prompt_parts.append(question.question)
        prompt_parts.append("")

        prompt_parts.append(
            "Please include: 1) Major feature development 2) Bug fixes 3) Refactoring 4) Testing 5) Deployment milestones"
        )

        return "\n".join(prompt_parts)

    def get_evaluator(self):
        """Return the evaluator for summary tasks"""
        from evaluators.summary_evaluator import SummaryEvaluator
        return SummaryEvaluator(self.config)
```

### Step 2: Create Evaluator Class

In `evaluators/summary_evaluator.py`:

```python
"""
Summary Task Evaluator
"""

from typing import Dict, List, Any
from datetime import datetime
from .base import BaseEvaluator, EvaluationResult, TaskEvaluationResult


class SummaryEvaluator(BaseEvaluator):
    """
    Summary Task Evaluator

    Evaluation methods:
    1. FactScore (decompose summary into atomic facts)
    2. ROUGE (lexical overlap with reference summary)
    3. Causal Accuracy (correctness of causal relationships between events)
    """

    def evaluate_single(
        self,
        question_id: str,
        predicted_answer: str,
        ground_truth: Any,
        question_type: str = None,
        **kwargs
    ) -> EvaluationResult:
        """Evaluate a single summary"""

        # Compute FactScore
        fact_score = self._compute_fact_score(
            predicted_answer,
            ground_truth,
            kwargs.get("event_graph")
        )

        # Compute ROUGE
        rouge_scores = self._compute_rouge(predicted_answer, ground_truth)

        # Compute causal accuracy
        causal_acc = self._compute_causal_accuracy(
            predicted_answer,
            kwargs.get("event_graph")
        )

        # Overall score
        overall_score = (
            fact_score["f1"] * 0.5 +
            rouge_scores["rouge-l"] * 0.3 +
            causal_acc * 0.2
        )

        correct = overall_score >= 0.6  # Threshold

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
        Compute FactScore

        Decompose summary into atomic facts, check if each fact is in the reference or event graph.
        """
        # Simplified implementation: sentence-level
        # In practice, use LLM or rules to decompose into atomic facts

        pred_sentences = self._split_sentences(summary)
        ref_sentences = self._split_sentences(reference)

        # Compute overlap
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
        """Compute ROUGE scores"""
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
            # If rouge-score is not installed, return 0
            return {"rouge-1": 0.0, "rouge-2": 0.0, "rouge-l": 0.0}

    def _compute_causal_accuracy(self, summary: str, event_graph: Dict) -> float:
        """
        Compute causal accuracy

        Check if causal relationships mentioned in the summary are consistent with the event graph.
        """
        # Simplified implementation: check keywords
        # In practice, use NLP or LLM to extract causal relationships

        if not event_graph:
            return 0.0

        # Extract causal relationships from event graph
        causal_pairs = []
        for edge in event_graph.get("edges", []):
            if edge.get("relation") == "causal":
                causal_pairs.append((edge["from"], edge["to"]))

        if not causal_pairs:
            return 1.0  # No causal relationships, default to correct

        # Check if these relationships are mentioned in the summary
        # (Simplified here, actual implementation needs more complex NLP)
        summary_lower = summary.lower()
        mentioned = 0

        for from_event, to_event in causal_pairs:
            # Simply check if both event IDs appear
            if from_event in summary_lower and to_event in summary_lower:
                mentioned += 1

        return mentioned / len(causal_pairs)

    def _split_sentences(self, text: str) -> List[str]:
        """Simple sentence splitting"""
        import re
        sentences = re.split(r'[.!?\n]', text)
        return [s.strip() for s in sentences if s.strip()]

    def evaluate_batch(
        self,
        predictions: List[Dict[str, Any]],
        ground_truths: List[Any],
        question_types: List[str] = None,
        **kwargs
    ) -> TaskEvaluationResult:
        """Batch evaluation"""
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

### Step 3: Prepare Dataset

Create `datasets/samples/c2_summary_sample.json`:

```json
{
  "test_cases": [
    {
      "case_id": "summary_001",
      "project_path": "/tmp/calmb_test_project",
      "event_graph": {
        "nodes": [
          {"id": "e1", "event": "Create React project", "date": "2026-01-10"},
          {"id": "e2", "event": "Add user authentication", "date": "2026-01-15"},
          {"id": "e3", "event": "Fix JWT bug", "date": "2026-01-20"},
          {"id": "e4", "event": "Deploy to production", "date": "2026-02-01"}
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
          "question": "Please summarize the project development progress from January 10 to February 1.",
          "ground_truth": "The project was created on January 10, followed by adding user authentication on January 15. A JWT-related bug was fixed on January 20. Finally, it was successfully deployed to production on February 1."
        }
      ]
    }
  ]
}
```

### Step 4: Register and Test

In `scripts/run_test.py`:

```python
from tasks.c2_summary import C2SummaryTask

AVAILABLE_TASKS = {
    "c1_qa": C1QATask,
    "c2_summary": C2SummaryTask,  # New addition
    # ...
}
```

Add configuration in `configs/tasks.yaml` (template already exists).

Test:

```bash
python scripts/run_test.py \
    --agent claude_code \
    --task c2_summary \
    --dataset datasets/samples \
    --max-questions 1
```

## Key Interface Descriptions

### BaseTask Required Methods

| Method | Description |
|--------|-------------|
| `load_test_cases()` | Load test cases from dataset |
| `format_prompt()` | Format question as prompt |
| `get_evaluator()` | Return corresponding evaluator instance |

### BaseEvaluator Required Methods

| Method | Description |
|--------|-------------|
| `evaluate_single()` | Evaluate a single question, return `EvaluationResult` |
| `evaluate_batch()` | Batch evaluation, return `TaskEvaluationResult` |

## Best Practices

1. **Unified Dataset Format**: Use standard JSON format
2. **Configurable Thresholds**: Put scoring thresholds in config files
3. **Detailed Metrics**: Include all intermediate metrics in the `metrics` dictionary
4. **Explanatory Notes**: Explain scoring reasons in `explanation`
5. **Error Handling**: Gracefully handle missing data and exceptions

## Advanced: Adding Extended Tier Tasks

Extended Tier tasks (E1-E5) require multi-channel support:

```python
class E1ChannelTask(BaseTask):
    """Cross-channel message tracking task"""

    def __init__(self, config: Dict[str, Any] = None):
        config = config or {}
        config["tier"] = "extended"  # Specify as Extended
        super().__init__(config)

    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        # Dataset contains multi-channel interaction history
        ...
```

Extended Tier tasks can only run on Agents that support multi-channel (like OpenClaw).

---

Questions? Refer to existing Task implementations or submit an Issue.
