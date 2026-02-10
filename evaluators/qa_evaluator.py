"""
QA Task Evaluator
Question answering task evaluator (applicable to C1 and other tasks)
"""

import re
from typing import Dict, List, Any
from datetime import datetime
from difflib import SequenceMatcher

from .base import BaseEvaluator, EvaluationResult, TaskEvaluationResult


class QAEvaluator(BaseEvaluator):
    """
    Question answering task evaluator

    Evaluation methods:
    1. Exact Match
    2. Partial Match (using string similarity)
    3. F1 Score (based on token overlap)
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)
        self.exact_match_threshold = config.get("exact_match_threshold", 0.9) if config else 0.9
        self.partial_match_threshold = config.get("partial_match_threshold", 0.6) if config else 0.6

    def evaluate_single(
        self,
        question_id: str,
        predicted_answer: str,
        ground_truth: Any,
        question_type: str = None,
        acceptable_answers: List[str] = None,
        **kwargs
    ) -> EvaluationResult:
        """
        Evaluate a single question

        Args:
            question_id: Question ID
            predicted_answer: Agent's predicted answer
            ground_truth: Ground truth answer
            question_type: Question type
            acceptable_answers: List of acceptable answers
            **kwargs: Other parameters
        """
        # Normalize answers
        pred_normalized = self._normalize_answer(predicted_answer)
        gt_normalized = self._normalize_answer(str(ground_truth))

        # Check acceptable answer list
        all_acceptable = [gt_normalized]
        if acceptable_answers:
            all_acceptable.extend([self._normalize_answer(a) for a in acceptable_answers])

        # Calculate match score
        exact_match = False
        best_score = 0.0
        best_match = gt_normalized

        for acceptable in all_acceptable:
            # Exact match
            if pred_normalized == acceptable:
                exact_match = True
                best_score = 1.0
                best_match = acceptable
                break

            # Partial match (string similarity)
            similarity = self._string_similarity(pred_normalized, acceptable)
            if similarity > best_score:
                best_score = similarity
                best_match = acceptable

        # Determine if correct (based on threshold)
        correct = best_score >= self.partial_match_threshold

        # Calculate F1 (based on token overlap)
        f1 = self._compute_f1(pred_normalized, gt_normalized)

        # Generate explanation
        if exact_match:
            explanation = "Exact match"
        elif correct:
            explanation = f"Partial match (similarity: {best_score:.2f})"
        else:
            explanation = f"Incorrect (similarity: {best_score:.2f})"

        return EvaluationResult(
            question_id=question_id,
            correct=correct,
            score=best_score,
            predicted_answer=predicted_answer,
            ground_truth=ground_truth,
            metrics={
                "exact_match": 1.0 if exact_match else 0.0,
                "similarity": best_score,
                "f1": f1
            },
            explanation=explanation,
            metadata={
                "question_type": question_type,
                "best_match": best_match
            }
        )

    def evaluate_batch(
        self,
        predictions: List[Dict[str, Any]],
        ground_truths: List[Any],
        question_types: List[str] = None,
        **kwargs
    ) -> TaskEvaluationResult:
        """
        Batch evaluation

        Args:
            predictions: List of prediction results, each element contains:
                {
                    "question_id": "...",
                    "answer": "...",
                    "acceptable_answers": [...] (optional)
                }
            ground_truths: List of ground truth answers
            question_types: List of question types
            **kwargs: Other parameters
        """
        results = []

        for i, (pred, gt) in enumerate(zip(predictions, ground_truths)):
            question_id = pred.get("question_id", f"q_{i}")
            predicted_answer = pred.get("answer", "")
            acceptable_answers = pred.get("acceptable_answers", None)
            qtype = question_types[i] if question_types and i < len(question_types) else None

            result = self.evaluate_single(
                question_id=question_id,
                predicted_answer=predicted_answer,
                ground_truth=gt,
                question_type=qtype,
                acceptable_answers=acceptable_answers
            )
            results.append(result)

        # Calculate overall metrics
        overall_metrics = self.compute_metrics(results)

        # Breakdown by question type
        breakdown_by_type = {}
        if question_types:
            breakdown_by_type = self.compute_breakdown_by_type(results, question_types)

        return TaskEvaluationResult(
            task_id=kwargs.get("task_id", "qa_task"),
            total_questions=len(predictions),
            results=results,
            overall_metrics=overall_metrics,
            breakdown_by_type=breakdown_by_type,
            timestamp=datetime.now().isoformat()
        )

    def _normalize_answer(self, text: str) -> str:
        """
        Normalize answer text

        - Convert to lowercase
        - Remove punctuation
        - Remove extra whitespace
        """
        # Convert to lowercase
        text = text.lower()

        # Remove punctuation (keep letters, numbers, Chinese characters)
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)

        # Remove extra whitespace
        text = ' '.join(text.split())

        return text.strip()

    def _string_similarity(self, s1: str, s2: str) -> float:
        """
        Calculate similarity between two strings (using SequenceMatcher)

        Returns:
            Similarity score between 0.0 and 1.0
        """
        return SequenceMatcher(None, s1, s2).ratio()

    def _compute_f1(self, prediction: str, ground_truth: str) -> float:
        """
        Calculate F1 score (based on token overlap)

        Args:
            prediction: Predicted answer
            ground_truth: Ground truth answer

        Returns:
            F1 score
        """
        pred_tokens = set(prediction.split())
        gt_tokens = set(ground_truth.split())

        if not pred_tokens or not gt_tokens:
            return 0.0

        # Calculate overlap
        overlap = pred_tokens & gt_tokens
        if not overlap:
            return 0.0

        # Calculate precision and recall
        precision = len(overlap) / len(pred_tokens)
        recall = len(overlap) / len(gt_tokens)

        # Calculate F1
        if precision + recall == 0:
            return 0.0

        f1 = 2 * precision * recall / (precision + recall)
        return f1

    def compute_metrics(self, results: List[EvaluationResult]) -> Dict[str, float]:
        """
        Calculate summary metrics for QA task

        Returns:
            Dictionary containing the following metrics:
            - accuracy: Accuracy rate
            - exact_match: Exact match rate
            - f1: Average F1 score
            - avg_similarity: Average similarity
        """
        if not results:
            return {
                "accuracy": 0.0,
                "exact_match": 0.0,
                "f1": 0.0,
                "avg_similarity": 0.0
            }

        correct_count = sum(1 for r in results if r.correct)
        exact_match_count = sum(r.metrics.get("exact_match", 0) for r in results)
        avg_f1 = sum(r.metrics.get("f1", 0) for r in results) / len(results)
        avg_similarity = sum(r.metrics.get("similarity", 0) for r in results) / len(results)

        return {
            "accuracy": correct_count / len(results),
            "exact_match": exact_match_count / len(results),
            "f1": avg_f1,
            "avg_similarity": avg_similarity,
            "precision": correct_count / len(results),
            "recall": correct_count / len(results)
        }
