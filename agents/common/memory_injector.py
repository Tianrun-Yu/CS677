"""
Memory Injector Base Class
Converts universal session history into Agent-specific memory formats
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Any


class MemoryInjector(ABC):
    """
    Memory Injector Base Class

    Each CLI Agent implements its own injector to convert universal format
    session history into the Agent's specific memory storage system.
    """

    def __init__(self, config: Dict[str, Any] = None):
        """
        Initialize memory injector

        Args:
            config: Agent configuration dictionary
        """
        self.config = config or {}

    @abstractmethod
    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        Inject session history into Agent's memory system

        Args:
            session_history: Universal format session history list
                [{
                    "session_id": "s1",
                    "date": "2026-01-10",
                    "turns": [
                        {"role": "user", "content": "..."},
                        {"role": "agent", "content": "...", "tool_calls": [...]}
                    ]
                }]
            project_path: Project directory path

        Returns:
            session_id: Session ID after injection (if applicable)

        Raises:
            RuntimeError: If injection fails
        """
        pass

    @abstractmethod
    def cleanup(self, project_path: str):
        """
        Clean up injected memory

        Args:
            project_path: Project directory path
        """
        pass

    def get_injection_stats(self, session_history: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Get injection statistics

        Args:
            session_history: Session history

        Returns:
            Statistics dictionary
        """
        total_sessions = len(session_history)
        total_turns = sum(len(s.get("turns", [])) for s in session_history)
        total_tool_calls = 0
        total_files_modified = set()

        for session in session_history:
            for turn in session.get("turns", []):
                if turn.get("role") == "agent":
                    tool_calls = turn.get("tool_calls", [])
                    total_tool_calls += len(tool_calls)

                    files = turn.get("files_modified", [])
                    total_files_modified.update(files)

        return {
            "total_sessions": total_sessions,
            "total_turns": total_turns,
            "total_tool_calls": total_tool_calls,
            "total_files_modified": len(total_files_modified)
        }
