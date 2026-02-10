# CLI Agent Memory Injection Design

## Problem Statement

Different CLI Agents store and access history in different ways:

| Agent | Memory Storage | Access Method |
|-------|---------------|---------------|
| **Claude Code** | `.claude/` session files | Via project directory context |
| **Cursor** | `.cursor/` directory | Auto-load project history |
| **Aider** | `.aider/` + Git commits | Git history + session files |
| **OpenClaw** | Vector database + session logs | Gateway API |

**Core Challenge**: How to make the same test dataset work for all Agents?

## Solution: Agent-Specific Memory Injector

### Architecture Design

```
Task (defines generic session history)
  ↓
MemoryInjector (Agent-specific injector)
  ↓
Agent (reads injected memory)
  ↓
Test execution
```

### 1. Generic Session History Format (Agent-agnostic)

```json
{
  "session_history": [
    {
      "session_id": "s1",
      "date": "2026-01-10",
      "turns": [
        {
          "role": "user",
          "content": "Help me create a new React project with TypeScript"
        },
        {
          "role": "agent",
          "content": "Sure, I'll use create-react-app to create a TypeScript project.",
          "tool_calls": [
            {
              "tool": "bash",
              "command": "npx create-react-app my-ecommerce --template typescript"
            }
          ],
          "files_modified": [
            "package.json",
            "tsconfig.json",
            "src/App.tsx"
          ]
        }
      ]
    }
  ]
}
```

### 2. Memory Injector Interface

```python
# agents/common/memory_injector.py

from abc import ABC, abstractmethod
from typing import Dict, List, Any
from pathlib import Path

class MemoryInjector(ABC):
    """
    Memory Injector Base Class

    Each Agent implements its own injector that converts generic
    session history into Agent-specific memory format.
    """

    @abstractmethod
    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        Inject session history into Agent's memory system

        Args:
            session_history: Session history in generic format
            project_path: Project path

        Returns:
            session_id: Session ID after injection (if applicable)
        """
        pass

    @abstractmethod
    def cleanup(self, project_path: str):
        """Clean up injected memory"""
        pass
```

### 3. Claude Code Memory Injector

Claude Code uses project directory + `.claude/` to store sessions:

```python
# agents/claude_code/claude_code_memory.py

class ClaudeCodeMemoryInjector(MemoryInjector):
    """Claude Code Memory Injector"""

    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        Inject memory for Claude Code

        Strategy:
        1. Create .claude/ directory in project
        2. Write session file
        3. Create corresponding code files (if files_modified exists)
        """
        project_dir = Path(project_path)
        claude_dir = project_dir / ".claude"
        claude_dir.mkdir(exist_ok=True)

        # Merge all session history
        all_turns = []
        for session in session_history:
            all_turns.extend(session["turns"])

        # Write session file
        session_file = claude_dir / "session.json"
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump({
                "turns": all_turns,
                "created_at": session_history[0]["date"] if session_history else None
            }, f, indent=2)

        # Create modified files (simulate historical operations)
        for turn in all_turns:
            if turn["role"] == "agent" and "files_modified" in turn:
                for file_path in turn["files_modified"]:
                    full_path = project_dir / file_path
                    full_path.parent.mkdir(parents=True, exist_ok=True)

                    # Create placeholder file
                    if not full_path.exists():
                        full_path.write_text(
                            f"// File created in session\n// {turn['content']}\n"
                        )

        # Create Git history (if tool_calls involve git)
        self._create_git_history(project_dir, all_turns)

        return "session"

    def _create_git_history(self, project_dir: Path, turns: List[Dict]):
        """Create Git history based on tool_calls"""
        import subprocess

        # Initialize Git (if not already)
        git_dir = project_dir / ".git"
        if not git_dir.exists():
            subprocess.run(["git", "init"], cwd=project_dir, capture_output=True)
            subprocess.run(
                ["git", "config", "user.name", "Test Agent"],
                cwd=project_dir,
                capture_output=True
            )
            subprocess.run(
                ["git", "config", "user.email", "test@example.com"],
                cwd=project_dir,
                capture_output=True
            )

        # Create commit for each turn involving file modifications
        for turn in turns:
            if turn["role"] == "agent" and "files_modified" in turn:
                # Stage files
                subprocess.run(["git", "add", "."], cwd=project_dir, capture_output=True)

                # Commit
                commit_msg = turn["content"][:72]  # Limit length
                subprocess.run(
                    ["git", "commit", "-m", commit_msg, "--allow-empty"],
                    cwd=project_dir,
                    capture_output=True
                )

    def cleanup(self, project_path: str):
        """Clean up .claude/ directory"""
        import shutil
        claude_dir = Path(project_path) / ".claude"
        if claude_dir.exists():
            shutil.rmtree(claude_dir)
```

### 4. Other Agent Injectors

#### Cursor Memory Injector

```python
class CursorMemoryInjector(MemoryInjector):
    """Cursor uses .cursor/ directory"""

    def inject_history(self, session_history, project_path):
        cursor_dir = Path(project_path) / ".cursor"
        cursor_dir.mkdir(exist_ok=True)

        # Cursor's session format (assumed)
        session_file = cursor_dir / "chat_history.json"
        # ... similar implementation
```

#### Aider Memory Injector

```python
class AiderMemoryInjector(MemoryInjector):
    """Aider primarily relies on Git history"""

    def inject_history(self, session_history, project_path):
        # Aider relies more on Git commits
        # Create complete Git history
        # ... implementation
```

#### OpenClaw Memory Injector

```python
class OpenClawMemoryInjector(MemoryInjector):
    """OpenClaw uses vector database"""

    def inject_history(self, session_history, project_path):
        # Inject session history via Gateway API
        import requests

        gateway_url = self.config.get("gateway_url")
        for session in session_history:
            requests.post(
                f"{gateway_url}/api/sessions/import",
                json=session
            )
```

### 5. Integration into BaseAgent

```python
# agents/common/base.py

class BaseAgent(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.memory_injector = self._create_memory_injector()

    def _create_memory_injector(self) -> MemoryInjector:
        """Create Memory Injector corresponding to this Agent"""
        # Subclasses can override this method
        return None

    def prepare_test_environment(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ):
        """
        Prepare test environment (inject memory)

        Called before executing tests, injects session history into Agent's memory system.
        """
        if self.memory_injector:
            return self.memory_injector.inject_history(session_history, project_path)
        return None

    def cleanup_test_environment(self, project_path: str):
        """Clean up test environment (remove injected memory)"""
        if self.memory_injector:
            self.memory_injector.cleanup(project_path)
```

### 6. Integration into Claude Code Agent

```python
# agents/claude_code/claude_code.py

from agents.claude_code.claude_code_memory import ClaudeCodeMemoryInjector

class ClaudeCodeAgent(BaseAgent):
    def _create_memory_injector(self) -> MemoryInjector:
        """Create Claude Code's memory injector"""
        return ClaudeCodeMemoryInjector(self.config)
```

### 7. Update Test Execution Flow

```python
# scripts/run_test.py

def run_task(agent, task, dataset_path):
    test_cases = task.load_test_cases(dataset_path)

    for test_case in test_cases:
        # 1. Prepare environment + inject memory
        agent.prepare_test_environment(
            session_history=test_case.session_history,
            project_path=test_case.project_path
        )

        # 2. Run tests
        for question in test_case.questions:
            prompt = task.format_prompt(question)
            response = agent.execute(prompt, context)
            # ... evaluation

        # 3. Clean up environment
        agent.cleanup_test_environment(test_case.project_path)
```

## Implementation Priority

### Phase 1: Claude Code (Immediate Implementation)

1. ✅ Implement `ClaudeCodeMemoryInjector`
2. ✅ Create real file structure for test projects
3. ✅ Generate Git history
4. ✅ Integrate into test flow

### Phase 2: Other Agents (Later)

- Cursor Memory Injector
- Aider Memory Injector
- OpenClaw Memory Injector

## Advantages

1. **Agent-agnostic**: Unified dataset format, independent of specific Agents
2. **Authenticity**: Injected memory includes real files and Git history
3. **Reproducibility**: Each test starts from the same initial state
4. **Isolation**: Each test case is independent, no interference
5. **Extensibility**: Adding new Agents only requires implementing new Injectors

## Example: Complete Flow

```
1. Dataset definition (generic format)
   session_history: [
     {session_id: "s1", turns: [...]}
   ]

2. ClaudeCodeMemoryInjector injection
   → Create .claude/session.json
   → Create src/components/ProductCard.tsx
   → Create Git commit "Create ProductCard component"

3. Claude Code execution
   → Read .claude/session.json
   → See project history
   → Answer "ProductCard"

4. Evaluation
   → Compare answer
   → Calculate metrics

5. Cleanup
   → Delete .claude/ directory
   → Optional: Keep project files for debugging
```

## Configuration Example

```yaml
# configs/agents.yaml

claude_code:
  memory_injection:
    enabled: true
    create_git_history: true
    create_files: true
    session_file_path: ".claude/session.json"

cursor:
  memory_injection:
    enabled: true
    session_file_path: ".cursor/chat_history.json"
```

---

This design ensures that **the same dataset can be tested on all CLI Agents** while maintaining the authenticity of each Agent's memory system!

## Cleanup and State Management

### Clean Before Inject (Recommended)

**Problem**: Running the same test multiple times without cleanup causes:
- Duplicate Git commits (history pollution)
- Incorrect test results (e.g., counting components twice)
- Non-reproducible evaluation

**Solution**: The `clean_before_inject` configuration ensures a clean state:

```yaml
# configs/agents.yaml
claude_code:
  clean_before_inject: true  # ✅ Clean existing project before each test
```

**Behavior**:
1. Before injecting history, check if project directory exists
2. If exists, delete entire directory (including .git)
3. Create fresh directory and inject clean history
4. Ensures reproducible test results

**Example**:

```bash
# First run
$ python scripts/run_test.py --agent claude_code --task c1_qa
→ Injecting memory for Claude Code at /tmp/calmb_test_project
→ Created 2 files
→ Created 3 Git commits

# Second run (with clean_before_inject=true)
$ python scripts/run_test.py --agent claude_code --task c1_qa
→ Cleaning existing project at /tmp/calmb_test_project
→ Successfully cleaned up existing project
→ Injecting memory for Claude Code at /tmp/calmb_test_project
→ Created 2 files
→ Created 3 Git commits
```

### Configuration Options

| Option | Default | Description |
|--------|---------|-------------|
| `create_git_history` | true | Create Git commits from session history |
| `create_files` | true | Create actual project files |
| `clean_before_inject` | true | Clean existing project before injection |
| `cleanup_git` | false | Remove .git after test (for space saving) |
| `cleanup_full` | false | Remove entire project after test |

### Recommended Configurations

**For Development/Debugging**:
```yaml
clean_before_inject: true   # Clean before each run
cleanup_git: false          # Keep Git for inspection
cleanup_full: false         # Keep files for debugging
```

**For CI/CD**:
```yaml
clean_before_inject: true   # Ensure clean state
cleanup_full: true          # Clean after test (save space)
```

**For Manual Testing**:
```yaml
clean_before_inject: false  # Keep existing state
cleanup_full: false         # Inspect results manually
```

### Demo Script

Run the demo to see the difference:

```bash
# See the effect of clean_before_inject
python scripts/demo_cleanup.py --mode both
```
