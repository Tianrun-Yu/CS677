# #!/usr/bin/env python3
# """
# CALMB Test Runner Script

# Usage:
#     python scripts/run_test.py --agent claude_code --tier core
#     python scripts/run_test.py --agent claude_code --task c1_qa
#     python scripts/run_test.py --agent claude_code --tier core --report
# """

# import argparse
# import sys
# import json
# import yaml
# from pathlib import Path
# from datetime import datetime
# from typing import Dict, Any, List

# # Add project root directory to path
# sys.path.insert(0, str(Path(__file__).parent.parent))

# from agents import BaseAgent, ConversationContext, ClaudeCodeAgent
# from tasks.base import BaseTask
# from tasks.c1_qa import C1QATask
# from evaluators.base import TaskEvaluationResult


# # Available agent mapping
# AVAILABLE_AGENTS = {
#     "claude_code": ClaudeCodeAgent,
#     # Add other agents later
# }

# # Available task mapping
# AVAILABLE_TASKS = {
#     "c1_qa": C1QATask,
#     # Add other tasks later
# }

# # Tier mapping
# TIER_TASKS = {
#     "core": ["c1_qa", "c2_summary", "c3_tool", "c4_preference", "c5_adversarial"],
#     "extended": ["e1_channel", "e2_email", "e3_identity", "e4_notification", "e5_integration"]
# }


# class TestRunner:
#     """Test runner"""

#     def __init__(self, config_dir: Path):
#         self.config_dir = config_dir
#         self.results_dir = Path("results")
#         self.results_dir.mkdir(exist_ok=True)

#         # Load configurations
#         self.agent_configs = self._load_yaml(config_dir / "agents.yaml")
#         self.task_configs = self._load_yaml(config_dir / "tasks.yaml")

#     def _load_yaml(self, path: Path) -> Dict:
#         """Load YAML configuration file"""
#         if not path.exists():
#             print(f"Warning: Config file not found: {path}")
#             return {}

#         with open(path, 'r', encoding='utf-8') as f:
#             return yaml.safe_load(f) or {}

#     def create_agent(self, agent_name: str) -> BaseAgent:
#         """Create agent instance"""
#         if agent_name not in AVAILABLE_AGENTS:
#             raise ValueError(f"Unknown agent: {agent_name}")

#         agent_class = AVAILABLE_AGENTS[agent_name]
#         config = self.agent_configs.get(agent_name, {})
#         config["name"] = agent_name

#         return agent_class(config)

#     def create_task(self, task_id: str) -> BaseTask:
#         """Create task instance"""
#         if task_id not in AVAILABLE_TASKS:
#             raise ValueError(f"Unknown task: {task_id}")

#         task_class = AVAILABLE_TASKS[task_id]
#         config = self.task_configs.get(task_id, {})
#         config["task_id"] = task_id

#         return task_class(config)

#     def run_task(
#         self,
#         agent: BaseAgent,
#         task: BaseTask,
#         dataset_path: str,
#         max_questions: int = None
#     ) -> TaskEvaluationResult:
#         """
#         Run a single task

#         Args:
#             agent: Agent instance
#             task: Task instance
#             dataset_path: Dataset path
#             max_questions: Maximum number of questions (for quick testing)

#         Returns:
#             TaskEvaluationResult: Evaluation result
#         """
#         print(f"\n{'='*70}")
#         print(f"Running Task: {task}")
#         print(f"Agent: {agent}")
#         print(f"{'='*70}\n")

#         # Load test cases
#         print(f"Loading test cases from {dataset_path}...")
#         test_cases = task.load_test_cases(dataset_path)
#         print(f"Loaded {len(test_cases)} test cases")

#         # Collect all questions
#         all_questions = []
#         all_contexts = []
#         for test_case in test_cases:
#             for question in test_case.questions:
#                 all_questions.append(question)
#                 all_contexts.append({
#                     "project_path": test_case.project_path,
#                     "session_history": test_case.session_history
#                 })

#         # Limit number of questions (for quick testing)
#         if max_questions:
#             all_questions = all_questions[:max_questions]
#             all_contexts = all_contexts[:max_questions]

#         print(f"Total questions: {len(all_questions)}")

#         # Prepare environment for each test case
#         for test_case in test_cases:
#             # Inject session history
#             session_summary = agent.prepare_test_environment(
#                 session_history=test_case.session_history,
#                 project_path=test_case.project_path
#             )

#         # Run tests
#         predictions = []
#         for i, (question, context) in enumerate(zip(all_questions, all_contexts), 1):
#             print(f"\n[{i}/{len(all_questions)}] {question.question_id} ({question.question_type})")
#             print(f"Q: {question.question[:100]}...")

#             try:
#                 # Prepare context (including session summary)
#                 conv_context = ConversationContext(
#                     session_id=question.question_id,
#                     history=[],
#                     project_path=context["project_path"]
#                 )

#                 # Format prompt (pass in session summary)
#                 context_with_summary = {**context}
#                 if "session_summary" not in context_with_summary:
#                     # Get session history from test_case and generate summary
#                     for tc in test_cases:
#                         if tc.project_path == context["project_path"]:
#                             # Simplified summary (detailed summary has already created project files via memory injector)
#                             context_with_summary["session_summary"] = (
#                                 f"Project path: {tc.project_path}\n"
#                                 f"Number of sessions: {len(tc.session_history)}\n"
#                                 "(Detailed history is reflected in project files and Git history)"
#                             )
#                             break

#                 prompt = task.format_prompt(question, context_with_summary)

#                 # Execute agent
#                 response = agent.execute(prompt, conv_context)

#                 print(f"A: {response.text[:100]}...")
#                 print(f"Latency: {response.latency:.2f}s")

#                 # Record prediction
#                 predictions.append({
#                     "question_id": question.question_id,
#                     "answer": response.text,
#                     "acceptable_answers": question.acceptable_answers
#                 })

#             except Exception as e:
#                 print(f"ERROR: {e}")
#                 predictions.append({
#                     "question_id": question.question_id,
#                     "answer": f"ERROR: {str(e)}",
#                     "acceptable_answers": question.acceptable_answers
#                 })

#         # Evaluate
#         print(f"\n{'='*70}")
#         print("Evaluating...")
#         print(f"{'='*70}\n")

#         evaluator = task.get_evaluator()
#         ground_truths = [q.ground_truth for q in all_questions]
#         question_types = [q.question_type for q in all_questions]

#         results = evaluator.evaluate_batch(
#             predictions=predictions,
#             ground_truths=ground_truths,
#             question_types=question_types,
#             task_id=task.task_id
#         )

#         return results

#     def print_results(self, results: TaskEvaluationResult):
#         """Print evaluation results"""
#         print(f"\n{'='*70}")
#         print(f"Task: {results.task_id}")
#         print(f"{'='*70}\n")

#         # Overall metrics
#         print("Overall Metrics:")
#         print(f"  Total Questions: {results.total_questions}")
#         print(f"  Accuracy:        {results.overall_metrics['accuracy']:.2%}")
#         print(f"  F1 Score:        {results.overall_metrics['f1']:.2%}")
#         if "exact_match" in results.overall_metrics:
#             print(f"  Exact Match:     {results.overall_metrics['exact_match']:.2%}")
#         print()

#         # Breakdown by type
#         if results.breakdown_by_type:
#             print("Breakdown by Question Type:")
#             print(f"  {'Type':<20} {'Accuracy':>10} {'F1':>10}")
#             print(f"  {'-'*20} {'-'*10} {'-'*10}")
#             for qtype, metrics in results.breakdown_by_type.items():
#                 accuracy = metrics.get("accuracy", 0)
#                 f1 = metrics.get("f1", 0)
#                 print(f"  {qtype:<20} {accuracy:>9.1%} {f1:>9.1%}")
#             print()

#     def save_results(
#         self,
#         results: TaskEvaluationResult,
#         agent_name: str,
#         task_id: str
#     ) -> Path:
#         """Save results to file"""
#         timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
#         filename = f"{agent_name}_{task_id}_{timestamp}.json"
#         output_path = self.results_dir / filename

#         evaluator = AVAILABLE_TASKS[task_id]().get_evaluator()
#         evaluator.save_results(results, str(output_path))

#         print(f"\nResults saved to: {output_path}")
#         return output_path


# def main():
#     parser = argparse.ArgumentParser(
#         description="CALMB - CLI Agent Long-Term Memory Benchmark"
#     )
#     parser.add_argument(
#         "--agent",
#         required=True,
#         choices=list(AVAILABLE_AGENTS.keys()),
#         help="Agent to test"
#     )
#     parser.add_argument(
#         "--task",
#         choices=list(AVAILABLE_TASKS.keys()),
#         help="Specific task to run (overrides --tier)"
#     )
#     parser.add_argument(
#         "--tier",
#         choices=["core", "extended"],
#         help="Run all tasks in a tier"
#     )
#     parser.add_argument(
#         "--dataset",
#         default="datasets",
#         help="Dataset directory path"
#     )
#     parser.add_argument(
#         "--config",
#         default="configs",
#         help="Config directory path"
#     )
#     parser.add_argument(
#         "--max-questions",
#         type=int,
#         help="Limit number of questions (for quick testing)"
#     )
#     parser.add_argument(
#         "--report",
#         action="store_true",
#         help="Generate HTML report"
#     )

#     args = parser.parse_args()

#     # Determine which tasks to run
#     tasks_to_run = []
#     if args.task:
#         tasks_to_run = [args.task]
#     elif args.tier:
#         tasks_to_run = [t for t in TIER_TASKS[args.tier] if t in AVAILABLE_TASKS]
#     else:
#         parser.error("Must specify either --task or --tier")

#     print(f"\n{'#'*70}")
#     print(f"#  CALMB - CLI Agent Long-Term Memory Benchmark")
#     print(f"#  Agent: {args.agent}")
#     print(f"#  Tasks: {', '.join(tasks_to_run)}")
#     print(f"{'#'*70}\n")

#     # Create test runner
#     runner = TestRunner(Path(args.config))

#     # Create agent
#     agent = runner.create_agent(args.agent)
#     print(f"Created agent: {agent}")

#     # Run all tasks
#     all_results = []
#     for task_id in tasks_to_run:
#         try:
#             task = runner.create_task(task_id)
#             results = runner.run_task(
#                 agent=agent,
#                 task=task,
#                 dataset_path=args.dataset,
#                 max_questions=args.max_questions
#             )

#             runner.print_results(results)
#             output_path = runner.save_results(results, args.agent, task_id)
#             all_results.append((task_id, results, output_path))

#         except FileNotFoundError as e:
#             print(f"\nWARNING: Skipping {task_id} - {e}")
#         except Exception as e:
#             print(f"\nERROR: Failed to run {task_id} - {e}")
#             import traceback
#             traceback.print_exc()

#     # Generate report
#     if args.report and all_results:
#         print(f"\n{'='*70}")
#         print("Generating report...")
#         print(f"{'='*70}\n")
#         # TODO: Implement HTML report generation
#         print("HTML report generation not yet implemented")

#     print(f"\n{'#'*70}")
#     print(f"#  Test Complete!")
#     print(f"#  Completed {len(all_results)} task(s)")
#     print(f"{'#'*70}\n")


# if __name__ == "__main__":
#     main()
#!/usr/bin/env python3
"""
CALMB Test Runner Script

Usage:
    python scripts/run_test.py --agent claude_code --tier core
    python scripts/run_test.py --agent claude_code --task c1_qa
    python scripts/run_test.py --agent claude_code --tier core --report
"""

import argparse
import sys
import json
import yaml
from pathlib import Path
from datetime import datetime
from typing import Dict, Any, List

# Add project root directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents import BaseAgent, ConversationContext, ClaudeCodeAgent
from tasks.base import BaseTask
from tasks.c1_qa import C1QATask
from tasks.c3_tool import C3ToolTask  # <-- ADDED
from evaluators.base import TaskEvaluationResult


# Available agent mapping
AVAILABLE_AGENTS = {
    "claude_code": ClaudeCodeAgent,
    # Add other agents later
}

# Available task mapping
AVAILABLE_TASKS = {
    "c1_qa": C1QATask,
    "c3_tool": C3ToolTask,  # <-- ADDED
    # Add other tasks later
}

# Tier mapping
TIER_TASKS = {
    "core": ["c1_qa", "c2_summary", "c3_tool", "c4_preference", "c5_adversarial"],
    "extended": ["e1_channel", "e2_email", "e3_identity", "e4_notification", "e5_integration"]
}


class TestRunner:
    """Test runner"""

    def __init__(self, config_dir: Path):
        self.config_dir = config_dir
        self.results_dir = Path("results")
        self.results_dir.mkdir(exist_ok=True)

        # Load configurations
        self.agent_configs = self._load_yaml(config_dir / "agents.yaml")
        self.task_configs = self._load_yaml(config_dir / "tasks.yaml")

    def _load_yaml(self, path: Path) -> Dict:
        """Load YAML configuration file"""
        if not path.exists():
            print(f"Warning: Config file not found: {path}")
            return {}

        with open(path, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f) or {}

    def create_agent(self, agent_name: str) -> BaseAgent:
        """Create agent instance"""
        if agent_name not in AVAILABLE_AGENTS:
            raise ValueError(f"Unknown agent: {agent_name}")

        agent_class = AVAILABLE_AGENTS[agent_name]
        config = self.agent_configs.get(agent_name, {})
        config["name"] = agent_name

        return agent_class(config)

    def create_task(self, task_id: str) -> BaseTask:
        """Create task instance"""
        if task_id not in AVAILABLE_TASKS:
            raise ValueError(f"Unknown task: {task_id}")

        task_class = AVAILABLE_TASKS[task_id]
        config = self.task_configs.get(task_id, {})
        config["task_id"] = task_id

        return task_class(config)

    def run_task(
        self,
        agent: BaseAgent,
        task: BaseTask,
        dataset_path: str,
        max_questions: int = None,
        case_id: str = None,
        max_cases: int = None
    ) -> TaskEvaluationResult:
        """
        Run a single task

        Args:
            agent: Agent instance
            task: Task instance
            dataset_path: Dataset path
            max_questions: Maximum number of questions (for quick testing)
            case_id: Run only the specified test case ID
            max_cases: Run only the first N test cases after filtering

        Returns:
            TaskEvaluationResult: Evaluation result
        """
        print(f"\n{'='*70}")
        print(f"Running Task: {task}")
        print(f"Agent: {agent}")
        print(f"{'='*70}\n")

        # Load test cases
        print(f"Loading test cases from {dataset_path}...")
        test_cases = task.load_test_cases(dataset_path)
        print(f"Loaded {len(test_cases)} test cases")

        # Optional case filtering
        if case_id:
            filtered = [tc for tc in test_cases if tc.case_id == case_id]
            if not filtered:
                raise ValueError(f"Case ID not found: {case_id}")
            test_cases = filtered
            print(f"Filtered to case_id={case_id}: {len(test_cases)} case")

        if max_cases is not None:
            if max_cases <= 0:
                raise ValueError(f"--max-cases must be > 0, got {max_cases}")
            test_cases = test_cases[:max_cases]
            print(f"Limited to first {len(test_cases)} case(s) by --max-cases")

        # Collect all questions
        all_questions = []
        all_contexts = []
        for test_case in test_cases:
            for question in test_case.questions:
                all_questions.append(question)
                all_contexts.append({
                    "project_path": test_case.project_path,
                    "session_history": test_case.session_history
                })

        # Limit number of questions (for quick testing)
        if max_questions:
            all_questions = all_questions[:max_questions]
            all_contexts = all_contexts[:max_questions]

        print(f"Total questions: {len(all_questions)}")

        # Only inject environments for test cases that are actually used in this run.
        selected_project_paths = {ctx["project_path"] for ctx in all_contexts}

        # Prepare environment for each test case
        for test_case in test_cases:
            if test_case.project_path not in selected_project_paths:
                continue
            # Inject session history
            session_summary = agent.prepare_test_environment(
                session_history=test_case.session_history,
                project_path=test_case.project_path
            )

        # Run tests
        predictions = []
        for i, (question, context) in enumerate(zip(all_questions, all_contexts), 1):
            print(f"\n[{i}/{len(all_questions)}] {question.question_id} ({question.question_type})")
            print(f"Q: {question.question[:100]}...")

            try:
                # Prepare context (including session summary)
                conv_context = ConversationContext(
                    session_id=question.question_id,
                    history=[],
                    project_path=context["project_path"]
                )

                # Format prompt (pass in session summary)
                context_with_summary = {**context}
                if "session_summary" not in context_with_summary:
                    # Get session history from test_case and generate summary
                    for tc in test_cases:
                        if tc.project_path == context["project_path"]:
                            # Simplified summary (detailed summary has already created project files via memory injector)
                            context_with_summary["session_summary"] = (
                                f"Project path: {tc.project_path}\n"
                                f"Number of sessions: {len(tc.session_history)}\n"
                                "(Detailed history is reflected in project files and Git history)"
                            )
                            break

                prompt = task.format_prompt(question, context_with_summary)

                # Execute agent
                response = agent.execute(prompt, conv_context)

                print(f"A: {response.text[:100]}...")
                print(f"Latency: {response.latency:.2f}s")

                # Record prediction
                predictions.append({
                    "question_id": question.question_id,
                    "answer": response.text,
                    "acceptable_answers": question.acceptable_answers
                })

            except Exception as e:
                print(f"ERROR: {e}")
                predictions.append({
                    "question_id": question.question_id,
                    "answer": f"ERROR: {str(e)}",
                    "acceptable_answers": question.acceptable_answers
                })

        # Evaluate
        print(f"\n{'='*70}")
        print("Evaluating...")
        print(f"{'='*70}\n")

        evaluator = task.get_evaluator()
        ground_truths = [q.ground_truth for q in all_questions]
        question_types = [q.question_type for q in all_questions]

        results = evaluator.evaluate_batch(
            predictions=predictions,
            ground_truths=ground_truths,
            question_types=question_types,
            task_id=task.task_id
        )

        return results

    def print_results(self, results: TaskEvaluationResult):
        """Print evaluation results"""
        print(f"\n{'='*70}")
        print(f"Task: {results.task_id}")
        print(f"{'='*70}\n")

        # Overall metrics
        print("Overall Metrics:")
        print(f"  Total Questions: {results.total_questions}")
        print(f"  Accuracy:        {results.overall_metrics['accuracy']:.2%}")
        print(f"  F1 Score:        {results.overall_metrics['f1']:.2%}")
        if "exact_match" in results.overall_metrics:
            print(f"  Exact Match:     {results.overall_metrics['exact_match']:.2%}")
        print()

        # Breakdown by type
        if results.breakdown_by_type:
            print("Breakdown by Question Type:")
            print(f"  {'Type':<20} {'Accuracy':>10} {'F1':>10}")
            print(f"  {'-'*20} {'-'*10} {'-'*10}")
            for qtype, metrics in results.breakdown_by_type.items():
                accuracy = metrics.get("accuracy", 0)
                f1 = metrics.get("f1", 0)
                print(f"  {qtype:<20} {accuracy:>9.1%} {f1:>9.1%}")
            print()

    def save_results(
        self,
        results: TaskEvaluationResult,
        agent_name: str,
        task_id: str
    ) -> Path:
        """Save results to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"{agent_name}_{task_id}_{timestamp}.json"
        output_path = self.results_dir / filename

        # IMPORTANT: create task with loaded config, then get evaluator
        # (minimal but safer than AVAILABLE_TASKS[task_id]())
        evaluator = self.create_task(task_id).get_evaluator()
        evaluator.save_results(results, str(output_path))

        print(f"\nResults saved to: {output_path}")
        return output_path


def main():
    parser = argparse.ArgumentParser(
        description="CALMB - CLI Agent Long-Term Memory Benchmark"
    )
    parser.add_argument(
        "--agent",
        required=True,
        choices=list(AVAILABLE_AGENTS.keys()),
        help="Agent to test"
    )
    parser.add_argument(
        "--task",
        choices=list(AVAILABLE_TASKS.keys()),
        help="Specific task to run (overrides --tier)"
    )
    parser.add_argument(
        "--tier",
        choices=["core", "extended"],
        help="Run all tasks in a tier"
    )
    parser.add_argument(
        "--dataset",
        default="datasets",
        help="Dataset directory path"
    )
    parser.add_argument(
        "--config",
        default="configs",
        help="Config directory path"
    )
    parser.add_argument(
        "--max-questions",
        type=int,
        help="Limit number of questions (for quick testing)"
    )
    parser.add_argument(
        "--case-id",
        help="Run only a specific test case ID (e.g., c3_s01_web_pnpm)"
    )
    parser.add_argument(
        "--max-cases",
        type=int,
        help="Limit number of test cases to run (after optional case filtering)"
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Generate HTML report"
    )

    args = parser.parse_args()

    # Determine which tasks to run
    tasks_to_run = []
    if args.task:
        tasks_to_run = [args.task]
    elif args.tier:
        tasks_to_run = [t for t in TIER_TASKS[args.tier] if t in AVAILABLE_TASKS]
    else:
        parser.error("Must specify either --task or --tier")

    print(f"\n{'#'*70}")
    print(f"#  CALMB - CLI Agent Long-Term Memory Benchmark")
    print(f"#  Agent: {args.agent}")
    print(f"#  Tasks: {', '.join(tasks_to_run)}")
    print(f"{'#'*70}\n")

    # Create test runner
    runner = TestRunner(Path(args.config))

    # Create agent
    agent = runner.create_agent(args.agent)
    print(f"Created agent: {agent}")

    # Run all tasks
    all_results = []
    for task_id in tasks_to_run:
        try:
            task = runner.create_task(task_id)
            results = runner.run_task(
                agent=agent,
                task=task,
                dataset_path=args.dataset,
                max_questions=args.max_questions,
                case_id=args.case_id,
                max_cases=args.max_cases
            )

            runner.print_results(results)
            output_path = runner.save_results(results, args.agent, task_id)
            all_results.append((task_id, results, output_path))

        except FileNotFoundError as e:
            print(f"\nWARNING: Skipping {task_id} - {e}")
        except Exception as e:
            print(f"\nERROR: Failed to run {task_id} - {e}")
            import traceback
            traceback.print_exc()

    # Generate report
    if args.report and all_results:
        print(f"\n{'='*70}")
        print("Generating report...")
        print(f"{'='*70}\n")
        # TODO: Implement HTML report generation
        print("HTML report generation not yet implemented")

    print(f"\n{'#'*70}")
    print(f"#  Test Complete!")
    print(f"#  Completed {len(all_results)} task(s)")
    print(f"{'#'*70}\n")


if __name__ == "__main__":
    main()
