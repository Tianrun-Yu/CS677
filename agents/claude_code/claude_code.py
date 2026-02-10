"""
Claude Code Agent Adapter
Implementation of Claude Code CLI adapter
"""

import subprocess
import json
import time
import re
from typing import Dict, List, Optional, Any
from pathlib import Path

from ..common.base import BaseAgent, AgentResponse, ConversationContext
from .claude_code_memory import ClaudeCodeMemoryInjector


class ClaudeCodeAgent(BaseAgent):
    """
    Claude Code CLI Agent

    Interacts with Claude Code using the `claude` command-line tool.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.command = config.get("command", "claude")
        self.model = config.get("model", "claude-sonnet-4.5")
        self.session_file = None

        # Verify Claude Code is available
        self._verify_installation()

    def _verify_installation(self):
        """Verify that Claude Code CLI is installed"""
        try:
            result = subprocess.run(
                [self.command, "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                raise RuntimeError(f"Claude Code CLI not found or not working")
        except FileNotFoundError:
            raise RuntimeError(
                f"Command '{self.command}' not found. "
                "Please install Claude Code CLI first."
            )

    def execute(
        self,
        prompt: str,
        context: Optional[ConversationContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Execute Claude Code command

        Send prompt and receive response via the `claude` command-line tool.
        """
        start_time = time.time()

        # Build command
        cmd = [self.command, prompt]

        # Set working directory
        working_dir = self.working_dir
        if context and context.project_path:
            working_dir = context.project_path

        # Set environment variables (if any)
        env = kwargs.get("env", None)

        try:
            # Execute command
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=working_dir,
                env=env
            )

            if result.returncode != 0:
                raise RuntimeError(
                    f"Claude Code execution failed: {result.stderr}"
                )

            # Parse output
            response_text = result.stdout.strip()
            latency = time.time() - start_time

            # Try to extract tool calls (if output contains them)
            tool_calls = self._extract_tool_calls(response_text)

            return AgentResponse(
                text=response_text,
                tool_calls=tool_calls,
                latency=latency,
                metadata={
                    "command": " ".join(cmd),
                    "stderr": result.stderr
                }
            )

        except subprocess.TimeoutExpired:
            raise TimeoutError(
                f"Claude Code execution timeout after {self.timeout}s"
            )

    def _extract_tool_calls(self, output: str) -> List[Dict[str, Any]]:
        """
        Extract tool call information from output

        Claude Code's output may contain traces of tool calls, for example:
        "I'll use the Read tool to check the file..."
        """
        tool_calls = []

        # Simple regex matching (can be adjusted based on actual output format)
        # Example: match "Using tool: Read" or "Calling Bash with command: ..."
        tool_pattern = r"(?:Using tool|Calling):\s*(\w+)(?:\s+with\s+(.+?))?"
        matches = re.finditer(tool_pattern, output, re.IGNORECASE)

        for match in matches:
            tool_name = match.group(1)
            tool_args = match.group(2) if match.group(2) else ""
            tool_calls.append({
                "tool": tool_name,
                "args": tool_args
            })

        return tool_calls if tool_calls else None

    def get_context(self) -> Dict[str, Any]:
        """
        Get Claude Code's context information

        Note: Claude Code does not directly expose internal context,
        this returns basic information like working directory.
        """
        context = {
            "working_dir": self.working_dir,
            "command": self.command,
            "model": self.model
        }

        # Try to get file list from current directory
        try:
            files = list(Path(self.working_dir).rglob("*"))
            context["file_count"] = len([f for f in files if f.is_file()])
            context["dir_count"] = len([f for f in files if f.is_dir()])
        except Exception:
            pass

        return context

    def reset(self):
        """
        Reset Claude Code session

        Each Claude Code call is independent,
        so resetting only needs to clear local state.
        """
        self.session_file = None
        # Claude Code itself is stateless, no additional cleanup needed

    def supports_tool_use(self) -> bool:
        """Claude Code supports tool use"""
        return True

    def supports_multi_channel(self) -> bool:
        """Claude Code does not support multi-channel"""
        return False

    def load_project(self, project_path: str):
        """
        Load project into Claude Code context

        Args:
            project_path: Project path
        """
        super().load_project(project_path)

        # Verify project path exists
        if not Path(project_path).exists():
            raise FileNotFoundError(f"Project path not found: {project_path}")

    def batch_execute(
        self,
        prompts: List[str],
        context: Optional[ConversationContext] = None
    ) -> List[AgentResponse]:
        """
        Batch execute multiple prompts (for testing)

        Args:
            prompts: List of prompts
            context: Conversation context

        Returns:
            List of responses
        """
        responses = []
        for prompt in prompts:
            try:
                response = self.execute(prompt, context)
                responses.append(response)
            except Exception as e:
                # Log error but continue
                responses.append(AgentResponse(
                    text=f"ERROR: {str(e)}",
                    metadata={"error": True}
                ))
        return responses

    def _create_memory_injector(self):
        """Create memory injector for Claude Code"""
        return ClaudeCodeMemoryInjector(self.config)
