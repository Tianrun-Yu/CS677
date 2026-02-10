# 如何添加新的 CLI Agent

本指南将教你如何将新的 CLI Agent（如 Cursor、Aider、OpenClaw 等）集成到 CALMB 框架中。

## 概览

添加新 Agent 需要 3 个步骤：

1. **创建 Agent 适配器类**（继承 `BaseAgent`）
2. **在配置文件中添加 Agent 配置**
3. **在运行脚本中注册 Agent**

## 步骤 1: 创建 Agent 适配器

在 `agents/` 目录下创建新目录，例如 `agents/cursor/`，然后创建文件 `agents/cursor/cursor.py`：

```python
"""
Cursor Agent Adapter
"""

import subprocess
from typing import Dict, List, Optional, Any
from agents.common.base import BaseAgent, AgentResponse, ConversationContext


class CursorAgent(BaseAgent):
    """
    Cursor CLI Agent 适配器

    假设 Cursor 提供了类似的 CLI 接口。
    """

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.command = config.get("command", "cursor")

        # 验证安装
        self._verify_installation()

    def _verify_installation(self):
        """验证 Cursor CLI 是否可用"""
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
        执行 Cursor 命令

        根据 Cursor 的实际 CLI 接口调整命令格式。
        """
        import time

        start_time = time.time()

        # 构建命令（根据 Cursor 实际 API 调整）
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
        """获取 Cursor 上下文信息"""
        return {
            "working_dir": self.working_dir,
            "command": self.command
        }

    def reset(self):
        """重置 Cursor 状态"""
        # Cursor 可能没有持久状态，无需特殊处理
        pass

    def supports_tool_use(self) -> bool:
        """Cursor 是否支持工具调用"""
        return True  # 根据实际情况调整

    def supports_multi_channel(self) -> bool:
        """Cursor 不支持多通道"""
        return False
```

### 关键方法说明

| 方法 | 必需？ | 说明 |
|------|--------|------|
| `__init__` | ✅ | 初始化 Agent，验证安装 |
| `execute` | ✅ | 执行单次对话，返回 `AgentResponse` |
| `get_context` | ✅ | 获取 Agent 当前上下文信息 |
| `reset` | ✅ | 重置 Agent 状态 |
| `supports_tool_use` | ❌ | 返回是否支持工具调用（默认 False） |
| `supports_multi_channel` | ❌ | 返回是否支持多通道（默认 False） |

### AgentResponse 结构

你的 `execute` 方法必须返回 `AgentResponse` 对象：

```python
AgentResponse(
    text="Agent 的文本回复",  # 必需
    tool_calls=[...],  # 可选：工具调用记录
    thinking="...",  # 可选：思考过程
    latency=1.23,  # 可选：响应延迟（秒）
    tokens_used=100,  # 可选：使用的 token 数
    metadata={...}  # 可选：其他元数据
)
```

## 步骤 2: 添加配置

在 `configs/agents.yaml` 中添加你的 Agent 配置：

```yaml
cursor:
  enabled: true
  command: "cursor"  # CLI 命令
  working_dir: "."
  timeout: 300
  # 其他自定义配置...
  api_key: "${CURSOR_API_KEY}"  # 如果需要
```

## 步骤 3: 注册 Agent

在 `scripts/run_test.py` 中导入并注册你的 Agent：

```python
# 在文件顶部导入
from agents.cursor.cursor import CursorAgent

# 在 AVAILABLE_AGENTS 字典中添加
AVAILABLE_AGENTS = {
    "claude_code": ClaudeCodeAgent,
    "cursor": CursorAgent,  # 新增
    # ...
}
```

## 步骤 4: 测试

```bash
# 测试你的 Agent
python scripts/run_test.py \
    --agent cursor \
    --task c1_qa \
    --dataset datasets/samples \
    --max-questions 5
```

## 高级功能

### 支持会话持久化

如果你的 Agent 支持保存/加载会话：

```python
def save_session(self, session_id: str, path: str):
    """保存会话到文件"""
    # 实现保存逻辑
    with open(path, 'w') as f:
        json.dump(self.session_data, f)

def load_session(self, path: str) -> str:
    """从文件加载会话"""
    # 实现加载逻辑
    with open(path, 'r') as f:
        self.session_data = json.load(f)
    return self.session_data["session_id"]
```

### 支持批量执行

如果你的 Agent 支持批量查询优化：

```python
def batch_execute(
    self,
    prompts: List[str],
    context: Optional[ConversationContext] = None
) -> List[AgentResponse]:
    """批量执行（可优化性能）"""
    # 实现批量执行逻辑
    return [self.execute(p, context) for p in prompts]
```

### 支持工具调用追踪

如果你的 Agent 暴露了工具调用信息：

```python
def _extract_tool_calls(self, output: str) -> List[Dict[str, Any]]:
    """从输出中提取工具调用"""
    # 根据 Agent 的实际输出格式解析
    tool_calls = []
    # ... 解析逻辑 ...
    return tool_calls
```

## 示例：添加 OpenClaw

OpenClaw 比较特殊，因为它支持多通道（Extended Tier）：

```python
# agents/openclaw/openclaw.py

class OpenClawAgent(BaseAgent):
    """OpenClaw 多通道代理适配器"""

    def __init__(self, config: Dict[str, Any]):
        super().__init__(config)
        self.gateway_url = config.get("gateway_url", "http://localhost:18789")
        self.channels = config.get("channels", ["telegram"])

    def supports_multi_channel(self) -> bool:
        """OpenClaw 支持多通道"""
        return True

    def execute(self, prompt: str, context: Optional[ConversationContext] = None, **kwargs):
        """通过 Gateway API 执行"""
        import requests

        # 通过 WebSocket 或 HTTP API 与 OpenClaw Gateway 通信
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

## 故障排查

### Agent 命令找不到

- 检查 `command` 配置是否正确
- 确保 CLI 工具在 PATH 中：`which <command>`
- 在 `_verify_installation` 中添加详细错误信息

### 超时问题

- 增加 `timeout` 配置值
- 检查 Agent 是否卡在等待用户输入
- 添加日志查看执行到哪一步

### 输出解析错误

- 检查 Agent 输出格式是否符合预期
- 添加日志打印原始输出：`print(result.stdout)`
- 使用正则表达式调试工具测试匹配模式

## 最佳实践

1. **详细的错误信息**：在异常中包含足够的上下文
2. **日志记录**：关键步骤添加日志（可选）
3. **配置验证**：在 `__init__` 中验证必需的配置项
4. **单元测试**：为你的 Agent 适配器编写测试
5. **文档注释**：清晰地说明每个方法的作用

## 贡献

完成 Agent 适配器后，欢迎提交 PR 到主仓库！请确保：

- [ ] 代码通过 `flake8` 和 `mypy` 检查
- [ ] 添加了单元测试
- [ ] 更新了 `README.md` 中的支持 Agent 列表
- [ ] 提供了示例配置

---

有问题？查看现有的 Agent 实现（如 `agents/claude_code/claude_code.py`）或提交 Issue。
