"""
Base Evaluator Interface
All evaluators must implement this interface
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass


@dataclass
class EvaluationResult:
    """Evaluation result for a single question"""
    question_id: str
    correct: bool
    score: float  # 0.0 - 1.0
    predicted_answer: str
    ground_truth: Any
    metrics: Dict[str, float]  # Detailed metrics
    explanation: str = ""  # Evaluation explanation
    metadata: Dict[str, Any] = None


@dataclass
class TaskEvaluationResult:
    """Evaluation result for entire task"""
    task_id: str
    total_questions: int
    results: List[EvaluationResult]
    overall_metrics: Dict[str, float]
    breakdown_by_type: Dict[str, Dict[str, float]]  # Breakdown by question type
    timestamp: str
    metadata: Dict[str, Any] = None

    def get_overall_score(self) -> float:
        """Get overall score"""
        return self.overall_metrics.get("f1", 0.0)

    def get_accuracy(self) -> float:
        """Get accuracy"""
        correct = sum(1 for r in self.results if r.correct)
        return correct / self.total_questions if self.total_questions > 0 else 0.0


class BaseEvaluator(ABC):
    """
    Base Evaluator Class

    All evaluators must inherit and implement this interface.
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize evaluator

        Args:
            config: Evaluator configuration
        """
        self.config = config or {}
        self.name = self.__class__.__name__

    @abstractmethod
    def evaluate_single(
        self,
        question_id: str,
        predicted_answer: str,
        ground_truth: Any,
        question_type: str = None,
        **kwargs
    ) -> EvaluationResult:
        """
        Evaluate answer for a single question

        Args:
            question_id: Question ID
            predicted_answer: Agent's predicted answer
            ground_truth: Ground truth answer
            question_type: Question type (optional)
            **kwargs: Other parameters

        Returns:
            EvaluationResult: Evaluation result
        """
        pass

    @abstractmethod
    def evaluate_batch(
        self,
        predictions: List[Dict[str, Any]],
        ground_truths: List[Any],
        question_types: List[str] = None,
        **kwargs
    ) -> TaskEvaluationResult:
        """
        Batch evaluate multiple questions

        Args:
            predictions: List of prediction results, each element contains question_id and answer
            ground_truths: List of ground truth answers
            question_types: List of question types (optional)
            **kwargs: Other parameters

        Returns:
            TaskEvaluationResult: Task evaluation result
        """
        pass

    def compute_metrics(
        self,
        results: List[EvaluationResult]
    ) -> Dict[str, float]:
        """
        Compute aggregate metrics

        Args:
            results: List of evaluation results

        Returns:
            Metrics dictionary containing precision, recall, f1, etc.
        """
        if not results:
            return {"precision": 0.0, "recall": 0.0, "f1": 0.0}

        # Basic accuracy
        correct = sum(1 for r in results if r.correct)
        accuracy = correct / len(results)

        # Average score
        avg_score = sum(r.score for r in results) / len(results)

        return {
            "accuracy": accuracy,
            "average_score": avg_score,
            "precision": accuracy,  # For most tasks, precision ≈ accuracy
            "recall": accuracy,
            "f1": accuracy
        }

    def compute_breakdown_by_type(
        self,
        results: List[EvaluationResult],
        question_types: List[str]
    ) -> Dict[str, Dict[str, float]]:
        """
        Break down metrics by question type

        Args:
            results: List of evaluation results
            question_types: List of question types

        Returns:
            Metrics dictionary for each question type
        """
        breakdown = {}

        # Group by type
        type_results = {}
        for result, qtype in zip(results, question_types):
            if qtype not in type_results:
                type_results[qtype] = []
            type_results[qtype].append(result)

        # Compute metrics for each type
        for qtype, qtype_results in type_results.items():
            breakdown[qtype] = self.compute_metrics(qtype_results)

        return breakdown

    def save_results(self, results: TaskEvaluationResult, output_path: str):
        """
        Save evaluation results to file

        Args:
            results: Evaluation results
            output_path: Output file path
        """
        import json
        from datetime import datetime

        output_data = {
            "task_id": results.task_id,
            "timestamp": results.timestamp or datetime.now().isoformat(),
            "total_questions": results.total_questions,
            "overall_metrics": results.overall_metrics,
            "breakdown_by_type": results.breakdown_by_type,
            "results": [
                {
                    "question_id": r.question_id,
                    "correct": r.correct,
                    "score": r.score,
                    "predicted_answer": r.predicted_answer,
                    "ground_truth": r.ground_truth,
                    "metrics": r.metrics,
                    "explanation": r.explanation
                }
                for r in results.results
            ],
            "metadata": results.metadata
        }

        with open(output_path, 'w', encoding='utf-8') as f:
            json.dump(output_data, f, indent=2, ensure_ascii=False)

    def load_results(self, input_path: str) -> TaskEvaluationResult:
        """
        Load evaluation results from file

        Args:
            input_path: Input file path

        Returns:
            TaskEvaluationResult: Evaluation results
        """
        import json

        with open(input_path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        results = [
            EvaluationResult(
                question_id=r["question_id"],
                correct=r["correct"],
                score=r["score"],
                predicted_answer=r["predicted_answer"],
                ground_truth=r["ground_truth"],
                metrics=r["metrics"],
                explanation=r.get("explanation", "")
            )
            for r in data["results"]
        ]

        return TaskEvaluationResult(
            task_id=data["task_id"],
            total_questions=data["total_questions"],
            results=results,
            overall_metrics=data["overall_metrics"],
            breakdown_by_type=data["breakdown_by_type"],
            timestamp=data["timestamp"],
            metadata=data.get("metadata")
        )

    def __str__(self) -> str:
        return f"{self.name}"

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__}>"
