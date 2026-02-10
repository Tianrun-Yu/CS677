"""
Base Agent Interface
All CLI Agents must implement this interface
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional, Any
from dataclasses import dataclass
from datetime import datetime


@dataclass
class AgentResponse:
    """Agent response structure"""
    text: str  # Text response
    tool_calls: List[Dict[str, Any]] = None  # Tool call records
    thinking: str = None  # Thinking process (if available)
    latency: float = 0.0  # Response latency (seconds)
    tokens_used: int = 0  # Number of tokens used
    metadata: Dict[str, Any] = None  # Other metadata


@dataclass
class ConversationContext:
    """Conversation context"""
    session_id: str
    history: List[Dict[str, str]]  # [{"role": "user/agent", "content": "..."}]
    project_path: str
    files_in_context: List[str] = None
    metadata: Dict[str, Any] = None


class BaseAgent(ABC):
    """
    CLI Agent base class

    All Agents (Claude Code, Cursor, OpenClaw, etc.) must inherit and implement this interface.
    """

    def __init__(self, config: Dict[str, Any]):
        """
        Initialize Agent

        Args:
            config: Agent configuration dictionary from configs/agents.yaml
        """
        self.config = config
        self.name = config.get("name", self.__class__.__name__)
        self.timeout = config.get("timeout", 300)
        self.working_dir = config.get("working_dir", ".")
        self.memory_injector = self._create_memory_injector()

    @abstractmethod
    def execute(
        self,
        prompt: str,
        context: Optional[ConversationContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Execute one conversation turn

        Args:
            prompt: User input prompt
            context: Conversation context (optional)
            **kwargs: Other parameters

        Returns:
            AgentResponse: Agent's response

        Raises:
            TimeoutError: If timeout occurs
            RuntimeError: If execution fails
        """
        pass

    @abstractmethod
    def get_context(self) -> Dict[str, Any]:
        """
        Get current Agent's context information

        Returns:
            Dictionary containing context information, for example:
            {
                "working_files": [...],
                "memory_usage": 1234,
                "session_length": 42,
                ...
            }
        """
        pass

    @abstractmethod
    def reset(self):
        """
        Reset Agent state (clear conversation history, cache, etc.)
        """
        pass

    def supports_tool_use(self) -> bool:
        """
        Whether tool use is supported

        Returns:
            True if supported, False otherwise
        """
        return False

    def supports_multi_channel(self) -> bool:
        """
        Whether multi-channel is supported (Extended Tier)

        Returns:
            True if supported, False otherwise
        """
        return False

    def get_tier(self) -> str:
        """
        Get the tier supported by this Agent

        Returns:
            "core" or "extended"
        """
        return "extended" if self.supports_multi_channel() else "core"

    def load_project(self, project_path: str):
        """
        Load project into Agent context

        Args:
            project_path: Project path
        """
        self.working_dir = project_path

    def save_session(self, session_id: str, path: str):
        """
        Save session to file

        Args:
            session_id: Session ID
            path: Save path
        """
        raise NotImplementedError("This agent does not support session saving")

    def load_session(self, path: str) -> str:
        """
        Load session from file

        Args:
            path: Session file path

        Returns:
            session_id: Loaded session ID
        """
        raise NotImplementedError("This agent does not support session loading")

    def _create_memory_injector(self):
        """
        Create Memory Injector for this Agent

        Subclasses can override this method to provide custom injectors.
        Returns None by default (no memory injection support).
        """
        return None

    def prepare_test_environment(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> Optional[str]:
        """
        Prepare test environment (inject memory)

        Called before running tests to inject session history into Agent's memory system.

        Args:
            session_history: List of session history
            project_path: Project path

        Returns:
            Optional session summary or session_id
        """
        if self.memory_injector:
            return self.memory_injector.inject_history(session_history, project_path)
        return None

    def cleanup_test_environment(self, project_path: str):
        """
        Clean up test environment (remove injected memory)

        Args:
            project_path: Project path
        """
        if self.memory_injector:
            self.memory_injector.cleanup(project_path)

    def __str__(self) -> str:
        return f"{self.name} (tier: {self.get_tier()})"

    def __repr__(self) -> str:
        return f"<{self.__class__.__name__} name='{self.name}'>"
