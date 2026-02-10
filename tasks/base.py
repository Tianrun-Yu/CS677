"""
Base Task Interface
All task modules must implement this interface
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any, Optional
from dataclasses import dataclass
from enum import Enum


class TaskTier(Enum):
    """Task Tier"""
    CORE = "core"  # All CLI Agents
    EXTENDED = "extended"  # Multi-channel agents only


@dataclass
class Question:
    """Question structure"""
    question_id: str
    task_id: str
    question_type: str  # Question type (e.g., single_hop, multi_hop, etc.)
    context: Dict[str, Any]  # Context information
    question: str  # Question text
    ground_truth: Any  # Ground truth answer
    acceptable_answers: List[Any] = None  # List of acceptable answers
    metadata: Dict[str, Any] = None  # Metadata


@dataclass
class TestCase:
    """Test case"""
    case_id: str
    task_id: str
    project_path: str  # Test project path
    session_history: List[Dict[str, str]]  # Session history
    questions: List[Question]  # Question list
    metadata: Dict[str, Any] = None


class BaseTask(ABC):
    """
    Base Task Class

    All tasks (C1-C5, E1-E5) must inherit and implement this interface.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize task

        Args:
            config: Task configuration dictionary
        """
        self.config = config
        self.task_id = config.get("task_id", self.__class__.__name__)
        self.name = config.get("name", "")
        self.description = config.get("description", "")
        self.tier = TaskTier(config.get("tier", "core"))

    @abstractmethod
    def load_test_cases(self, dataset_path: str) -> List[TestCase]:
        """
        Load test cases from dataset

        Args:
            dataset_path: Dataset path

        Returns:
            List of test cases
        """
        pass

    @abstractmethod
    def format_prompt(
        self,
        question: Question,
        context: Optional[Dict[str, Any]] = None
    ) -> str:
        """
        Format question into prompt

        Args:
            question: Question object
            context: Additional context (optional)

        Returns:
            Formatted prompt string
        """
        pass

    @abstractmethod
    def get_evaluator(self):
        """
        Get the evaluator for this task

        Returns:
            Evaluator instance
        """
        pass

    def get_question_types(self) -> List[str]:
        """
        Get question types supported by this task

        Returns:
            List of question types
        """
        return []

    def validate_test_case(self, test_case: TestCase) -> bool:
        """
        Validate the test case

        Args:
            test_case: Test case

        Returns:
            True if valid, False otherwise
        """
        # Basic validation
        if not test_case.case_id:
            return False
        if not test_case.questions:
            return False
        return True

    def prepare_environment(self, test_case: TestCase):
        """
        Prepare test environment (e.g., set up project directory, initialize Git, etc.)

        Args:
            test_case: Test case
        """
        pass

    def cleanup_environment(self, test_case: TestCase):
        """
        Clean up test environment

        Args:
            test_case: Test case
        """
        pass

    def get_statistics(self, test_cases: List[TestCase]) -> Dict[str, Any]:
        """
        Get statistics of test cases

        Args:
            test_cases: List of test cases

        Returns:
            Statistics dictionary
        """
        total_questions = sum(len(tc.questions) for tc in test_cases)
        question_type_counts = {}

        for tc in test_cases:
            for q in tc.questions:
                qtype = q.question_type
                question_type_counts[qtype] = question_type_counts.get(qtype, 0) + 1

        return {
            "total_cases": len(test_cases),
            "total_questions": total_questions,
            "question_type_distribution": question_type_counts,
            "avg_questions_per_case": total_questions / len(test_cases) if test_cases else 0
        }

    def __str__(self) -> str:
        return f"{self.task_id}: {self.name} ({self.tier.value})"

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} id='{self.task_id}' tier='{self.tier.value}'>"
