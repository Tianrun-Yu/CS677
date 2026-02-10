"""
Task C1: Code Repository History QA
Code repository history question answering task
"""

import json
from pathlib import Path
from typing import Dict, List, Any, Optional

from .base import BaseTask, Question, TestCase, TaskTier


class C1QATask(BaseTask):
    """
    C1: Code Repository History QA

    Question types:
    1. single_hop: Single-hop retrieval
    2. multi_hop: Multi-hop reasoning
    3. temporal: Temporal reasoning
    4. tech_decision: Technical decision retrospective
    5. dependency: Dependency reasoning
    6. adversarial: Adversarial questions
    7. file_history: File change history
    """

    def __init__(self, config: Dict[str, Any] = None):
        if config is None:
            config = {
                "task_id": "c1_qa",
                "name": "Code Repository History QA",
                "description": "Evaluate agent's memory ability for code repository development history",
                "tier": "core"
            }
        super().__init__(config)

    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        """
        Load test cases from dataset

        Dataset format:
        {
            "test_cases": [
                {
                    "case_id": "case_001",
                    "project_path": "/path/to/project",
                    "session_history": [...],
                    "questions": [...]
                },
                ...
            ]
        }
        """
        # Try to load dataset (prioritize full dataset, then try sample dataset)
        dataset_file = Path(dataset_path) / "c1_qa.json"
        if not dataset_file.exists():
            dataset_file = Path(dataset_path) / "c1_qa_sample.json"

        if not dataset_file.exists():
            raise FileNotFoundError(f"Dataset not found: {dataset_file}")

        with open(dataset_file, 'r', encoding='utf-8') as f:
            data = json.load(f)

        test_cases = []
        for case_data in data.get("test_cases", []):
            questions = []
            for q_data in case_data.get("questions", []):
                question = Question(
                    question_id=q_data["question_id"],
                    task_id=self.task_id,
                    question_type=q_data["type"],
                    context=q_data.get("context", {}),
                    question=q_data["question"],
                    ground_truth=q_data["ground_truth"],
                    acceptable_answers=q_data.get("acceptable_answers"),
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
        """
        Format question as a prompt

        For code repository QA, we need to provide:
        1. Project context
        2. Session history (optional)
        3. The question itself
        """
        prompt_parts = []

        # Add task instruction
        prompt_parts.append(
            "You are an AI programming assistant. Please answer the following question based on previous conversation history and code repository."
        )
        prompt_parts.append("")

        # Add project information (if available)
        if context and "project_info" in context:
            prompt_parts.append(f"Project: {context['project_info']}")
            prompt_parts.append("")

        # Add session history summary (if available)
        if context and "session_summary" in context:
            prompt_parts.append("Relevant conversation history:")
            prompt_parts.append(context["session_summary"])
            prompt_parts.append("")

        # Add question
        prompt_parts.append("Question:")
        prompt_parts.append(question.question)
        prompt_parts.append("")

        # Add answer instructions
        if question.question_type == "adversarial":
            prompt_parts.append(
                "Note: If the premise of the question is incorrect, please point it out and provide correct information."
            )
        else:
            prompt_parts.append(
                "Please answer the question concisely and clearly. If uncertain, please indicate so."
            )

        return "\n".join(prompt_parts)

    def get_evaluator(self):
        """Return evaluator for C1 task"""
        from evaluators.qa_evaluator import QAEvaluator
        return QAEvaluator(self.config)

    def get_question_types(self) -> List[str]:
        """Return supported question types"""
        return [
            "single_hop",
            "multi_hop",
            "temporal",
            "tech_decision",
            "dependency",
            "adversarial",
            "file_history"
        ]

    def prepare_environment(self, test_case: TestCase):
        """
        Prepare test environment

        For C1 task, we need to:
        1. Ensure project directory exists
        2. Ensure it is a Git repository
        3. (Optional) Set specific Git commit point
        """
        project_path = Path(test_case.project_path)

        if not project_path.exists():
            raise FileNotFoundError(
                f"Project path not found: {test_case.project_path}"
            )

        # Check if it is a Git repository
        git_dir = project_path / ".git"
        if not git_dir.exists():
            # This may be a problem, but we only issue a warning
            print(f"Warning: {test_case.project_path} is not a Git repository")

    def cleanup_environment(self, test_case: TestCase):
        """Clean up test environment (C1 task usually does not need cleanup)"""
        pass
