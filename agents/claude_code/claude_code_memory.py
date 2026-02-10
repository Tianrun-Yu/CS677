"""
Claude Code Memory Injector
Injects test session history and project state for Claude Code
"""

import json
import subprocess
from pathlib import Path
from typing import Dict, List, Any
from datetime import datetime

from ..common.memory_injector import MemoryInjector


class ClaudeCodeMemoryInjector(MemoryInjector):
    """
    Claude Code Memory Injector

    Strategy:
    1. Create real code files in the project directory (based on files_modified)
    2. Create Git history (based on tool_calls and turns)
    3. Inject session history as prompts (Claude Code has no persistent session files)
    """

    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        Prepare project environment for Claude Code

        Since Claude Code does not support persistent sessions, we inject memory by:
        1. Creating real project files
        2. Creating Git history
        3. Returning a session summary for the test framework to add to prompts
        """
        import shutil

        project_dir = Path(project_path)

        # Clean up existing project to ensure clean state (if enabled)
        if self.config.get("clean_before_inject", True):
            if project_dir.exists():
                print(f"  → Cleaning existing project at {project_path}")
                try:
                    shutil.rmtree(project_dir)
                    print(f"  → Successfully cleaned up existing project")
                except Exception as e:
                    print(f"  ⚠ Warning: Could not fully clean project: {e}")
                    # Continue anyway - we'll try to work with existing structure

        project_dir.mkdir(parents=True, exist_ok=True)

        print(f"  → Injecting memory for Claude Code at {project_path}")

        # 1. Initialize Git (if needed)
        if self.config.get("create_git_history", True):
            self._init_git_repo(project_dir)

        # 2. Create project files
        if self.config.get("create_files", True):
            files_created = self._create_project_files(project_dir, session_history)
            print(f"  → Created {len(files_created)} files")

        # 3. Create Git history
        if self.config.get("create_git_history", True):
            commits_created = self._create_git_history(project_dir, session_history)
            print(f"  → Created {commits_created} Git commits")

        # 4. Generate session summary (for adding to prompts)
        summary = self._generate_session_summary(session_history)

        stats = self.get_injection_stats(session_history)
        print(f"  → Injected {stats['total_sessions']} sessions, "
              f"{stats['total_turns']} turns, "
              f"{stats['total_tool_calls']} tool calls")

        return summary

    def _init_git_repo(self, project_dir: Path):
        """Initialize Git repository"""
        git_dir = project_dir / ".git"
        if git_dir.exists():
            return  # Already exists

        subprocess.run(
            ["git", "init"],
            cwd=project_dir,
            capture_output=True,
            check=True
        )

        # Configure Git user (for testing)
        subprocess.run(
            ["git", "config", "user.name", "Test Agent"],
            cwd=project_dir,
            capture_output=True
        )
        subprocess.run(
            ["git", "config", "user.email", "test@calmb.ai"],
            cwd=project_dir,
            capture_output=True
        )

    def _create_project_files(
        self,
        project_dir: Path,
        session_history: List[Dict[str, Any]]
    ) -> List[str]:
        """
        Create project files based on session history

        Returns:
            List of created files
        """
        files_created = []

        for session in session_history:
            for turn in session.get("turns", []):
                if turn.get("role") != "agent":
                    continue

                # Find file modifications
                files_modified = turn.get("files_modified", [])
                for file_path in files_modified:
                    full_path = project_dir / file_path
                    full_path.parent.mkdir(parents=True, exist_ok=True)

                    # Skip if file already exists
                    if full_path.exists():
                        continue

                    # Create file content
                    content = self._generate_file_content(file_path, turn)
                    full_path.write_text(content, encoding='utf-8')
                    files_created.append(file_path)

        return files_created

    def _generate_file_content(self, file_path: str, turn: Dict[str, Any]) -> str:
        """
        Generate file content

        Generate reasonable placeholder content based on file type and turn information
        """
        file_path_lower = file_path.lower()

        # Generate content based on file extension
        if file_path_lower.endswith('.tsx') or file_path_lower.endswith('.jsx'):
            component_name = Path(file_path).stem
            return f"""// {component_name} Component
// Created in session: {turn.get('content', 'Unknown')[:50]}

import React from 'react';

export const {component_name} = () => {{
  return (
    <div className="{component_name.lower()}">
      <h2>{component_name}</h2>
    </div>
  );
}};

export default {component_name};
"""

        elif file_path_lower.endswith('.ts') or file_path_lower.endswith('.js'):
            return f"""// {Path(file_path).stem}
// Created in session: {turn.get('content', 'Unknown')[:50]}

export const example = () => {{
  // Implementation
}};
"""

        elif file_path_lower.endswith('.json'):
            return json.dumps({
                "_comment": f"Created in session: {turn.get('content', 'Unknown')[:50]}",
                "version": "1.0.0"
            }, indent=2)

        elif file_path_lower.endswith('.md'):
            return f"""# {Path(file_path).stem}

Created in session: {turn.get('content', 'Unknown')}
"""

        else:
            # Generic file
            return f"# {Path(file_path).name}\n# {turn.get('content', 'Unknown')[:100]}\n"

    def _create_git_history(
        self,
        project_dir: Path,
        session_history: List[Dict[str, Any]]
    ) -> int:
        """
        Create Git commits based on session history

        Returns:
            Number of commits created
        """
        commits_created = 0

        for session in session_history:
            session_date = session.get("date", "2026-01-01")

            for i, turn in enumerate(session.get("turns", [])):
                if turn.get("role") != "agent":
                    continue

                # Create commit if there are file modifications or tool calls
                has_changes = (
                    turn.get("files_modified") or
                    turn.get("tool_calls")
                )

                if not has_changes:
                    continue

                # Stage all changes
                subprocess.run(
                    ["git", "add", "."],
                    cwd=project_dir,
                    capture_output=True
                )

                # Generate commit message
                commit_msg = turn.get("content", "Update")[:72]  # Limit length

                # Commit (using session date)
                env = {
                    "GIT_AUTHOR_DATE": f"{session_date}T10:00:00",
                    "GIT_COMMITTER_DATE": f"{session_date}T10:00:00"
                }

                result = subprocess.run(
                    ["git", "commit", "-m", commit_msg, "--allow-empty"],
                    cwd=project_dir,
                    capture_output=True,
                    env={**subprocess.os.environ, **env}
                )

                if result.returncode == 0:
                    commits_created += 1

        return commits_created

    def _generate_session_summary(self, session_history: List[Dict[str, Any]]) -> str:
        """
        Generate session summary (for adding to prompts)

        This is the primary memory source for Claude Code, as it does not support persistent sessions.
        """
        summary_parts = ["Summary of previous conversation history:\n"]

        for session in session_history:
            session_id = session.get("session_id", "unknown")
            date = session.get("date", "unknown")
            summary_parts.append(f"Session {session_id} ({date}):")

            for turn in session.get("turns", []):
                role = turn.get("role", "unknown")
                content = turn.get("content", "")

                if role == "user":
                    summary_parts.append(f"  User: {content}")
                elif role == "agent":
                    summary_parts.append(f"  Assistant: {content}")

                    # Add tool call information
                    tool_calls = turn.get("tool_calls", [])
                    if tool_calls:
                        for tool_call in tool_calls:
                            tool_name = tool_call.get("tool", "unknown")
                            if tool_name == "bash":
                                cmd = tool_call.get("command", "")
                                summary_parts.append(f"    → Executed command: {cmd}")

                    # Add file modification information
                    files_modified = turn.get("files_modified", [])
                    if files_modified:
                        summary_parts.append(f"    → Modified files: {', '.join(files_modified)}")

            summary_parts.append("")  # Blank line to separate sessions

        return "\n".join(summary_parts)

    def cleanup(self, project_path: str):
        """
        Clean up test environment

        Note: Whether to delete project files is determined by configuration
        """
        import shutil

        project_dir = Path(project_path)

        # By default, do not delete the entire project directory (for easier debugging)
        # Only clean up Git repository
        if self.config.get("cleanup_git", False):
            git_dir = project_dir / ".git"
            if git_dir.exists():
                shutil.rmtree(git_dir)

        # If full cleanup is configured, delete the entire project
        if self.config.get("cleanup_full", False):
            if project_dir.exists():
                shutil.rmtree(project_dir)
