# How to Add a New CLI Agent

This guide will teach you how to integrate new CLI Agents (such as Cursor, Aider, OpenClaw, etc.) into the CALMB framework.

## Overview

Adding a new Agent requires 3 steps:

1. **Create an Agent Adapter Class** (inheriting from `BaseAgent`)
2. **Add Agent Configuration to the config file**
3. **Register the Agent in the run script**

## Step 1: Create Agent Adapter

Create a new directory in the `agents/` directory, for example `agents/cursor/`, and create a file `agents/cursor/cursor.py`:

```python
"""
Cursor Agent Adapter
"""

import subprocess
from typing import Dict, List, Optional, Any
from agents.common.base import BaseAgent, AgentResponse, ConversationContext


class CursorAgent(BaseAgent):
    """
    Cursor CLI Agent Adapter

    Assumes Cursor provides a similar CLI interface.
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.command = config.get("command", "cursor")

        # Verify installation
        self._verify_installation()

    def _verify_installation(self):
        """Verify that Cursor CLI is available"""
        try:
            result = subprocess.run(
                [self.command, "--version"],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode != 0:
                raise RuntimeError(f"Cursor CLI not working")
        except FileNotFoundError:
            raise RuntimeError(f"Command '{self.command}' not found")

    def execute(
        self,
        prompt: str,
        context: Optional[ConversationContext] = None,
        **kwargs
    ) -> AgentResponse:
        """
        Execute Cursor command

        Adjust command format based on Cursor's actual CLI interface.
        """
        import time

        start_time = time.time()

        # Build command (adjust based on Cursor's actual API)
        cmd = [self.command, "chat", "--prompt", prompt]

        if context and context.project_path:
            cmd.extend(["--project", context.project_path])

        try:
            result = subprocess.run(
                cmd,
                capture_output=True,
                text=True,
                timeout=self.timeout,
                cwd=self.working_dir
            )

            if result.returncode != 0:
                raise RuntimeError(f"Cursor execution failed: {result.stderr}")

            latency = time.time() - start_time

            return AgentResponse(
                text=result.stdout.strip(),
                latency=latency,
                metadata={
                    "command": " ".join(cmd),
                    "stderr": result.stderr
                }
            )

        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Cursor timeout after {self.timeout}s")

    def get_context(self) -> Dict[str, Any]:
        """Get Cursor context information"""
        return {
            "working_dir": self.working_dir,
            "command": self.command
        }

    def reset(self):
        """Reset Cursor state"""
        # Cursor may not have persistent state, no special handling needed
        pass

    def supports_tool_use(self) -> bool:
        """Whether Cursor supports tool calls"""
        return True  # Adjust based on actual capabilities

    def supports_multi_channel(self) -> bool:
        """Cursor does not support multi-channel"""
        return False
```

### Key Method Descriptions

| Method | Required? | Description |
|--------|-----------|-------------|
| `__init__` | ✅ | Initialize Agent, verify installation |
| `execute` | ✅ | Execute a single conversation, return `AgentResponse` |
| `get_context` | ✅ | Get Agent's current context information |
| `reset` | ✅ | Reset Agent state |
| `supports_tool_use` | ❌ | Return whether tool calls are supported (default False) |
| `supports_multi_channel` | ❌ | Return whether multi-channel is supported (default False) |

### AgentResponse Structure

Your `execute` method must return an `AgentResponse` object:

```python
AgentResponse(
    text="Agent's text response",  # Required
    tool_calls=[...],  # Optional: Tool call records
    thinking="...",  # Optional: Thinking process
    latency=1.23,  # Optional: Response latency (seconds)
    tokens_used=100,  # Optional: Number of tokens used
    metadata={...}  # Optional: Other metadata
)
```

## Step 2: Add Configuration

Add your Agent configuration in `configs/agents.yaml`:

```yaml
cursor:
  enabled: true
  command: "cursor"  # CLI command
  working_dir: "."
  timeout: 300
  # Other custom configuration...
  api_key: "${CURSOR_API_KEY}"  # If needed
```

## Step 3: Register Agent

Import and register your Agent in `scripts/run_test.py`:

```python
# Import at the top of the file
from agents.cursor.cursor import CursorAgent

# Add to the AVAILABLE_AGENTS dictionary
AVAILABLE_AGENTS = {
    "claude_code": ClaudeCodeAgent,
    "cursor": CursorAgent,  # New addition
    # ...
}
```

## Step 4: Test

```bash
# Test your Agent
python scripts/run_test.py \
    --agent cursor \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

## Advanced Features

### Support for Session Persistence

If your Agent supports saving/loading sessions:

```python
def save_session(self, session_id: str, path: str):
    """Save session to file"""
    # Implement save logic
    with open(path, 'w') as f:
        json.dump(self.session_data, f)

def load_session(self, path: str) -> str:
    """Load session from file"""
    # Implement load logic
    with open(path, 'r') as f:
        self.session_data = json.load(f)
    return self.session_data["session_id"]
```

### Support for Batch Execution

If your Agent supports batch query optimization:

```python
def batch_execute(
    self,
    prompts: List[str],
    context: Optional[ConversationContext] = None
) -> List[AgentResponse]:
    """Batch execution (can optimize performance)"""
    # Implement batch execution logic
    return [self.execute(p, context) for p in prompts]
```

### Support for Tool Call Tracking

If your Agent exposes tool call information:

```python
def _extract_tool_calls(self, output: str) -> List[Dict[str, Any]]:
    """Extract tool calls from output"""
    # Parse based on Agent's actual output format
    tool_calls = []
    # ... parsing logic ...
    return tool_calls
```

## Example: Adding OpenClaw

OpenClaw is special because it supports multi-channel (Extended Tier):

```python
# agents/openclaw/openclaw.py

class OpenClawAgent(BaseAgent):
    """OpenClaw multi-channel agent adapter"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.gateway_url = config.get("gateway_url", "http://localhost:18789")
        self.channels = config.get("channels", ["telegram"])

    def supports_multi_channel(self) -> bool:
        """OpenClaw supports multi-channel"""
        return True

    def execute(self, prompt: str, context: Optional[ConversationContext] = None, **kwargs):
        """Execute via Gateway API"""
        import requests

        # Communicate with OpenClaw Gateway via WebSocket or HTTP API
        response = requests.post(
            f"{self.gateway_url}/api/agent",
            json={
                "prompt": prompt,
                "session_id": context.session_id if context else None,
                "channel": kwargs.get("channel", self.channels[0])
            },
            timeout=self.timeout
        )

        data = response.json()
        return AgentResponse(
            text=data["text"],
            tool_calls=data.get("tool_calls"),
            latency=data.get("latency", 0)
        )
```

## Troubleshooting

### Agent Command Not Found

- Check if the `command` configuration is correct
- Ensure the CLI tool is in PATH: `which <command>`
- Add detailed error messages in `_verify_installation`

### Timeout Issues

- Increase the `timeout` configuration value
- Check if the Agent is stuck waiting for user input
- Add logs to see where execution is stuck

### Output Parsing Errors

- Check if the Agent's output format matches expectations
- Add logs to print raw output: `print(result.stdout)`
- Use regex debugging tools to test match patterns

## Best Practices

1. **Detailed Error Messages**: Include enough context in exceptions
2. **Logging**: Add logs at key steps (optional)
3. **Configuration Validation**: Validate required config items in `__init__`
4. **Unit Tests**: Write tests for your Agent adapter
5. **Documentation**: Clearly explain what each method does

## Contributing

After completing your Agent adapter, feel free to submit a PR to the main repository! Please ensure:

- [ ] Code passes `flake8` and `mypy` checks
- [ ] Unit tests have been added
- [ ] Updated the supported Agent list in `README.md`
- [ ] Provided sample configuration

---

Questions? Check existing Agent implementations (like `agents/claude_code/claude_code.py`) or submit an Issue.
