"""
C3 Tool-Use Memory Evaluator

Evaluate agent answers for tool-use memory task (C3).
Key requirement:
- Agent should output a single JSON object (recommended by task prompt)
- Evaluator parses JSON and scores using structured matching.

Supported question types:
1) command_recall
2) tool_param_memory
3) tool_result_reasoning
4) dependency_change_tracking
"""

import ast
import json
import re
from typing import Dict, List, Any, Optional, Tuple
from datetime import datetime
from difflib import SequenceMatcher

from .base import BaseEvaluator, EvaluationResult, TaskEvaluationResult


class C3ToolEvaluator(BaseEvaluator):
    """
    C3 tool-use memory evaluator

    Scoring strategy:
    - command_recall: strict exact match for command sequence (score 1.0/0.0 by default)
    - tool_param_memory / tool_result_reasoning: structured similarity score (0-1)
    - dependency_change_tracking: if "events" exists -> event-level F1; else structured similarity

    Thresholds:
    - command_recall: require exact match (default)
    - others: partial match threshold (default 0.6)
    """

    def __init__(self, config: Dict[str, Any] = None):
        super().__init__(config)

        # Keep naming consistent with QAEvaluator; fall back to defaults if not provided.
        # (Note: configs/tasks.yaml currently doesn't define evaluation for c3_tool)
        evaluation_cfg = {}
        if config and isinstance(config, dict):
            evaluation_cfg = config.get("evaluation", {}) or {}

        # For non-command questions, we treat score >= partial_match_threshold as correct
        self.partial_match_threshold = evaluation_cfg.get("partial_match_threshold", 0.6)

        # For command recall, we enforce exact match by default
        self.command_exact_required = evaluation_cfg.get("command_exact_required", True)

    # ---------------------------
    # Main evaluation interfaces
    # ---------------------------

    def evaluate_single(
        self,
        question_id: str,
        predicted_answer: str,
        ground_truth: Any,
        question_type: str = None,
        acceptable_answers: List[Any] = None,
        **kwargs
    ) -> EvaluationResult:
        """
        Evaluate a single C3 question

        Args:
            question_id: Question ID
            predicted_answer: Agent output text
            ground_truth: Ground truth JSON/dict
            question_type: One of C3 types
            acceptable_answers: (unused for C3; kept for interface compatibility)
        """
        pred_obj, parse_ok = self._parse_json_from_text(predicted_answer)

        if not parse_ok:
            return EvaluationResult(
                question_id=question_id,
                correct=False,
                score=0.0,
                predicted_answer=predicted_answer,
                ground_truth=ground_truth,
                metrics={"parse_ok": 0.0, "score": 0.0},
                explanation="Failed to parse JSON output",
                metadata={"question_type": question_type}
            )

        # Type-specific scoring
        if question_type == "command_recall":
            score, exact_match = self._score_command_recall(pred_obj, ground_truth)
            if self.command_exact_required:
                correct = bool(exact_match)
            else:
                correct = score >= self.partial_match_threshold

            explanation = "Exact command sequence match" if exact_match else f"Command mismatch (score={score:.2f})"
            return EvaluationResult(
                question_id=question_id,
                correct=correct,
                score=1.0 if exact_match else score,
                predicted_answer=predicted_answer,
                ground_truth=ground_truth,
                metrics={
                    "parse_ok": 1.0,
                    "exact_match": 1.0 if exact_match else 0.0,
                    "score": 1.0 if exact_match else score
                },
                explanation=explanation,
                metadata={"question_type": question_type}
            )

        if question_type == "dependency_change_tracking":
            score = self._score_dependency_tracking(pred_obj, ground_truth)
            correct = score >= self.partial_match_threshold
            return EvaluationResult(
                question_id=question_id,
                correct=correct,
                score=score,
                predicted_answer=predicted_answer,
                ground_truth=ground_truth,
                metrics={"parse_ok": 1.0, "score": score},
                explanation=f"{'Correct' if correct else 'Incorrect'} (score={score:.2f})",
                metadata={"question_type": question_type}
            )

        # Default structured scoring for other question types
        score = self._score_structured(pred_obj, ground_truth)
        correct = score >= self.partial_match_threshold

        return EvaluationResult(
            question_id=question_id,
            correct=correct,
            score=score,
            predicted_answer=predicted_answer,
            ground_truth=ground_truth,
            metrics={"parse_ok": 1.0, "score": score},
            explanation=f"{'Correct' if correct else 'Incorrect'} (score={score:.2f})",
            metadata={"question_type": question_type}
        )

    def evaluate_batch(
        self,
        predictions: List[Dict[str, Any]],
        ground_truths: List[Any],
        question_types: List[str] = None,
        **kwargs
    ) -> TaskEvaluationResult:
        """
        Batch evaluation (same pattern as QAEvaluator)

        predictions element format:
        {
            "question_id": "...",
            "answer": "...",
            "acceptable_answers": [...] (optional)
        }
        """
        results: List[EvaluationResult] = []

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

        overall_metrics = self.compute_metrics(results)

        breakdown_by_type = {}
        if question_types:
            breakdown_by_type = self.compute_breakdown_by_type(results, question_types)

        return TaskEvaluationResult(
            task_id=kwargs.get("task_id", "c3_tool"),
            total_questions=len(predictions),
            results=results,
            overall_metrics=overall_metrics,
            breakdown_by_type=breakdown_by_type,
            timestamp=datetime.now().isoformat()
        )

    # ---------------------------
    # Metrics summary (override)
    # ---------------------------

    def compute_metrics(self, results: List[EvaluationResult]) -> Dict[str, float]:
        """
        Compute summary metrics for C3 task

        We report:
        - accuracy: correct rate (based on threshold/exact match rules)
        - f1: use average_score as a proxy (since scores are 0-1 partial credits)
        - avg_score: average of r.score
        - json_parse_rate: how often JSON parsing succeeded
        """
        if not results:
            return {
                "accuracy": 0.0,
                "f1": 0.0,
                "avg_score": 0.0,
                "json_parse_rate": 0.0,
                "precision": 0.0,
                "recall": 0.0
            }

        correct_count = sum(1 for r in results if r.correct)
        avg_score = sum(r.score for r in results) / len(results)
        parse_rate = sum(r.metrics.get("parse_ok", 0.0) for r in results) / len(results)

        # For C3, we treat avg_score as the main "F1-like" indicator
        return {
            "accuracy": correct_count / len(results),
            "f1": avg_score,
            "avg_score": avg_score,
            "json_parse_rate": parse_rate,
            "precision": correct_count / len(results),
            "recall": correct_count / len(results)
        }

    # ---------------------------
    # JSON parsing helpers
    # ---------------------------

    def _parse_json_from_text(self, text: str) -> Tuple[Optional[Any], bool]:
        """
        Best-effort JSON extraction:
        1) Strip markdown fences
        2) Extract first {...} block by naive brace bounds
        3) json.loads
        4) fallback: ast.literal_eval for python-dict-like outputs
        """
        if not text or not isinstance(text, str):
            return None, False

        cleaned = text.strip()
        cleaned = re.sub(r"```(?:json)?", "", cleaned, flags=re.IGNORECASE).replace("```", "").strip()

        start = cleaned.find("{")
        end = cleaned.rfind("}")
        if start == -1 or end == -1 or end <= start:
            return None, False

        candidate = cleaned[start:end + 1].strip()

        # Fix common trailing comma issues: { "a": 1, } or [1,2,]
        candidate = re.sub(r",\s*([}\]])", r"\1", candidate)

        try:
            return json.loads(candidate), True
        except Exception:
            pass

        # Fallback: parse python literal dict/list (safe for literals)
        try:
            obj = ast.literal_eval(candidate)
            # We only accept dict as the top-level for this task
            if isinstance(obj, dict):
                return obj, True
            return None, False
        except Exception:
            return None, False

    # ---------------------------
    # Scoring helpers (type-specific)
    # ---------------------------

    def _score_command_recall(self, pred_obj: Any, gt_obj: Any) -> Tuple[float, bool]:
        """
        command_recall:
        Expect JSON:
        - pred: {"commands": ["cmd1", "cmd2", ...]}
        - gt:   {"commands": ["cmd1", "cmd2", ...]}

        Return:
        - score: partial sequence similarity in [0, 1]
        - exact_match: bool
        """
        if not isinstance(gt_obj, dict) or "commands" not in gt_obj:
            return 0.0, False
        if not isinstance(pred_obj, dict) or "commands" not in pred_obj:
            return 0.0, False

        gt_cmds = gt_obj.get("commands", [])
        pred_cmds = pred_obj.get("commands", [])

        if not isinstance(gt_cmds, list) or not isinstance(pred_cmds, list):
            return 0.0, False

        gt_norm = [self._normalize_command(c) for c in gt_cmds if isinstance(c, str)]
        pred_norm = [self._normalize_command(c) for c in pred_cmds if isinstance(c, str)]

        exact = (gt_norm == pred_norm)
        if exact:
            return 1.0, True

        # Partial score: compare full command sequences while preserving order.
        # This keeps strict exact-match behavior for correctness, but provides
        # a more informative non-binary score for analysis.
        pred_seq = "\n".join(pred_norm)
        gt_seq = "\n".join(gt_norm)
        score = SequenceMatcher(None, pred_seq, gt_seq).ratio()
        return score, False

    def _score_dependency_tracking(self, pred_obj: Any, gt_obj: Any) -> float:
        """
        dependency_change_tracking:
        Two common patterns in gt:
        A) {"package":"axios","events":[{"date":...,"action":...,"version":...,"command":...}, ...]}
        B) {"added_version": "...", "upgraded_version": "...", "upgrade_command": "..."}  (simple dict)

        If "events" exists -> event F1 + optional package match.
        Otherwise -> structured scoring.
        """
        if not isinstance(gt_obj, dict) or not isinstance(pred_obj, dict):
            return self._score_structured(pred_obj, gt_obj)

        if "events" in gt_obj and isinstance(gt_obj.get("events"), list):
            gt_events = gt_obj.get("events", [])
            pred_events = pred_obj.get("events", [])

            events_f1 = self._events_f1(pred_events, gt_events)

            # Package field (optional)
            pkg_score = None
            if "package" in gt_obj:
                pkg_score = self._string_similarity_keep_punct(
                    str(pred_obj.get("package", "")),
                    str(gt_obj.get("package", ""))
                )

            if pkg_score is None:
                return events_f1

            # Do not let package-name match dominate dependency-history scoring.
            # Event correctness should carry most of the score.
            return 0.85 * events_f1 + 0.15 * pkg_score

        # Fallback to structured scoring
        return self._score_structured(pred_obj, gt_obj)

    # ---------------------------
    # Structured scoring (generic)
    # ---------------------------

    def _score_structured(self, pred: Any, gt: Any, key_hint: Optional[str] = None) -> float:
        """
        Recursively score pred against gt:
        - dict: average over gt keys
        - list: order-sensitive element match (for primitives), special-case events
        - str: string similarity (command-like keys keep punctuation)
        - numbers/bool: exact equality
        """
        if gt is None:
            return 1.0 if pred is None else 0.0

        if isinstance(gt, (int, float, bool)):
            return 1.0 if pred == gt else 0.0

        if isinstance(gt, str):
            if not isinstance(pred, str):
                return 0.0
            if key_hint and "command" in key_hint:
                return self._string_similarity_keep_punct(pred, gt)
            return self._string_similarity(pred, gt)

        if isinstance(gt, dict):
            if not isinstance(pred, dict):
                return 0.0
            keys = list(gt.keys())
            if not keys:
                return 1.0
            scores = []
            for k in keys:
                # special-case events list
                if k == "events" and isinstance(gt.get(k), list):
                    scores.append(self._events_f1(pred.get(k, []), gt.get(k, [])))
                else:
                    scores.append(self._score_structured(pred.get(k, None), gt.get(k, None), key_hint=str(k)))
            return sum(scores) / len(scores) if scores else 0.0

        if isinstance(gt, list):
            if not isinstance(pred, list):
                return 0.0
            if not gt:
                return 1.0

            # If this list is list-of-dicts, use set-F1 on stringified items as fallback
            if all(isinstance(x, dict) for x in gt):
                return self._list_of_dicts_f1(pred, gt)

            # Otherwise, order-sensitive primitive matching
            matches = 0
            for a, b in zip(pred, gt):
                if isinstance(b, str) and isinstance(a, str):
                    # If this looks like commands list, keep punctuation
                    if key_hint == "commands":
                        if self._normalize_command(a) == self._normalize_command(b):
                            matches += 1
                    else:
                        if self._normalize_answer(a) == self._normalize_answer(b):
                            matches += 1
                else:
                    if a == b:
                        matches += 1

            return matches / len(gt)

        # Unknown types
        return 0.0

    # ---------------------------
    # Low-level utilities
    # ---------------------------

    def _normalize_answer(self, text: str) -> str:
        """
        Reuse the same normalization style as QAEvaluator:
        - lowercase
        - remove punctuation (keep letters/numbers/Chinese)
        - collapse whitespace
        """
        text = text.lower()
        text = re.sub(r'[^\w\s\u4e00-\u9fff]', ' ', text)
        text = ' '.join(text.split())
        return text.strip()

    def _normalize_command(self, cmd: str) -> str:
        """
        Command normalization (DO NOT remove '-' '=' '/'):
        - strip
        - remove leading '$'
        - collapse whitespace
        - lowercase
        """
        cmd = cmd.strip()
        cmd = re.sub(r"^\$+\s*", "", cmd)
        cmd = re.sub(r"\s+", " ", cmd)
        return cmd.strip().lower()

    def _string_similarity(self, s1: str, s2: str) -> float:
        """
        Similarity for natural language fields:
        normalize answer then SequenceMatcher
        """
        n1 = self._normalize_answer(s1)
        n2 = self._normalize_answer(s2)
        return SequenceMatcher(None, n1, n2).ratio()

    def _string_similarity_keep_punct(self, s1: str, s2: str) -> float:
        """
        Similarity for command-like strings:
        keep punctuation, normalize as command
        """
        n1 = self._normalize_command(s1)
        n2 = self._normalize_command(s2)
        return SequenceMatcher(None, n1, n2).ratio()

    def _events_f1(self, pred_events: Any, gt_events: Any) -> float:
        """
        Compute F1 over event sets. Each event identity uses:
        (date, action, version)
        """
        if not isinstance(gt_events, list) or not gt_events:
            return 0.0
        if not isinstance(pred_events, list) or not pred_events:
            return 0.0

        gt_set = set()
        for e in gt_events:
            t = self._event_identity(e)
            if t:
                gt_set.add(t)

        pred_set = set()
        for e in pred_events:
            t = self._event_identity(e)
            if t:
                pred_set.add(t)

        if not gt_set or not pred_set:
            return 0.0

        tp = len(gt_set & pred_set)
        precision = tp / len(pred_set) if pred_set else 0.0
        recall = tp / len(gt_set) if gt_set else 0.0

        if precision + recall == 0:
            return 0.0
        return 2 * precision * recall / (precision + recall)

    def _event_identity(self, e: Any) -> Optional[Tuple[str, str, str]]:
        """
        Normalize an event dict into identity tuple.
        """
        if not isinstance(e, dict):
            return None
        date = str(e.get("date", "")).strip()
        action = str(e.get("action", "")).strip().lower()
        version = str(e.get("version", "")).strip()
        version = version.lstrip("v")  # allow v1.2.3 vs 1.2.3
        if not date or not action or not version:
            return None
        return (date, action, version)

    def _list_of_dicts_f1(self, pred_list: List[Any], gt_list: List[Any]) -> float:
        """
        Fallback for list-of-dicts when we don't have a known schema:
        - stringify dicts into stable-ish representations
        - compute set overlap ratio against gt
        """
        if not isinstance(pred_list, list) or not isinstance(gt_list, list) or not gt_list:
            return 0.0

        def freeze(d: Dict[str, Any]) -> str:
            # stable key order
            items = []
            for k in sorted(d.keys()):
                items.append(f"{k}={d.get(k)}")
            return "|".join(items)

        gt_set = set(freeze(x) for x in gt_list if isinstance(x, dict))
        pred_set = set(freeze(x) for x in pred_list if isinstance(x, dict))

        if not gt_set or not pred_set:
            return 0.0

        tp = len(gt_set & pred_set)
        precision = tp / len(pred_set)
        recall = tp / len(gt_set)
        if precision + recall == 0:
            return 0.0
        return 2 * precision * recall / (precision + recall)
