# CLI Agent 记忆注入设计

## 问题陈述

不同的 CLI Agent 存储和访问历史记录的方式不同：

| Agent | 记忆存储方式 | 访问方式 |
|-------|------------|---------|
| **Claude Code** | `.claude/` 会话文件 | 通过项目目录上下文 |
| **Cursor** | `.cursor/` 目录 | 自动加载项目历史 |
| **Aider** | `.aider/` + Git commits | Git 历史 + 会话文件 |
| **OpenClaw** | 向量数据库 + 会话记录 | Gateway API |

**核心挑战**：如何让同一个测试数据集适用于所有 Agent？

## 解决方案：Agent-Specific Memory Injector

### 架构设计

```
Task (定义通用的会话历史)
  ↓
MemoryInjector (Agent 特定的注入器)
  ↓
Agent (读取注入的记忆)
  ↓
测试执行
```

### 1. 通用会话历史格式（Agent 无关）

```json
{
  "session_history": [
    {
      "session_id": "s1",
      "date": "2026-01-10",
      "turns": [
        {
          "role": "user",
          "content": "帮我创建一个新的 React 项目，用 TypeScript"
        },
        {
          "role": "agent",
          "content": "好的，我会使用 create-react-app 创建 TypeScript 项目。",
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

### 2. Memory Injector 接口

```python
# agents/common/memory_injector.py

from abc import ABC, abstractmethod
from typing import Dict, List, Any
from pathlib import Path

class MemoryInjector(ABC):
    """
    记忆注入器基类

    每个 Agent 实现自己的注入器，将通用会话历史转换为
    Agent 特定的记忆格式。
    """

    @abstractmethod
    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        将会话历史注入到 Agent 的记忆系统中

        Args:
            session_history: 通用格式的会话历史
            project_path: 项目路径

        Returns:
            session_id: 注入后的会话 ID（如果适用）
        """
        pass

    @abstractmethod
    def cleanup(self, project_path: str):
        """清理注入的记忆"""
        pass
```

### 3. Claude Code Memory Injector

Claude Code 使用项目目录 + `.claude/` 存储会话：

```python
# agents/claude_code/claude_code_memory.py

class ClaudeCodeMemoryInjector(MemoryInjector):
    """Claude Code 记忆注入器"""

    def inject_history(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ) -> str:
        """
        为 Claude Code 注入记忆

        策略：
        1. 在项目目录创建 .claude/ 目录
        2. 写入会话文件
        3. 创建对应的代码文件（如果有 files_modified）
        """
        project_dir = Path(project_path)
        claude_dir = project_dir / ".claude"
        claude_dir.mkdir(exist_ok=True)

        # 合并所有会话历史
        all_turns = []
        for session in session_history:
            all_turns.extend(session["turns"])

        # 写入会话文件
        session_file = claude_dir / "session.json"
        with open(session_file, 'w', encoding='utf-8') as f:
            json.dump({
                "turns": all_turns,
                "created_at": session_history[0]["date"] if session_history else None
            }, f, indent=2)

        # 创建被修改的文件（模拟历史操作）
        for turn in all_turns:
            if turn["role"] == "agent" and "files_modified" in turn:
                for file_path in turn["files_modified"]:
                    full_path = project_dir / file_path
                    full_path.parent.mkdir(parents=True, exist_ok=True)

                    # 创建占位文件
                    if not full_path.exists():
                        full_path.write_text(
                            f"// File created in session\n// {turn['content']}\n"
                        )

        # 创建 Git 历史（如果有 tool_calls 涉及 git）
        self._create_git_history(project_dir, all_turns)

        return "session"

    def _create_git_history(self, project_dir: Path, turns: List[Dict]):
        """根据 tool_calls 创建 Git 历史"""
        import subprocess

        # 初始化 Git（如果还没有）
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

        # 为每个涉及文件修改的 turn 创建 commit
        for turn in turns:
            if turn["role"] == "agent" and "files_modified" in turn:
                # 暂存文件
                subprocess.run(["git", "add", "."], cwd=project_dir, capture_output=True)

                # 提交
                commit_msg = turn["content"][:72]  # 限制长度
                subprocess.run(
                    ["git", "commit", "-m", commit_msg, "--allow-empty"],
                    cwd=project_dir,
                    capture_output=True
                )

    def cleanup(self, project_path: str):
        """清理 .claude/ 目录"""
        import shutil
        claude_dir = Path(project_path) / ".claude"
        if claude_dir.exists():
            shutil.rmtree(claude_dir)
```

### 4. 其他 Agent 的注入器

#### Cursor Memory Injector

```python
class CursorMemoryInjector(MemoryInjector):
    """Cursor 使用 .cursor/ 目录"""

    def inject_history(self, session_history, project_path):
        cursor_dir = Path(project_path) / ".cursor"
        cursor_dir.mkdir(exist_ok=True)

        # Cursor 的会话格式（假设）
        session_file = cursor_dir / "chat_history.json"
        # ... 类似实现
```

#### Aider Memory Injector

```python
class AiderMemoryInjector(MemoryInjector):
    """Aider 主要依赖 Git 历史"""

    def inject_history(self, session_history, project_path):
        # Aider 更多依赖 Git commits
        # 创建完整的 Git 历史
        # ... 实现
```

#### OpenClaw Memory Injector

```python
class OpenClawMemoryInjector(MemoryInjector):
    """OpenClaw 使用向量数据库"""

    def inject_history(self, session_history, project_path):
        # 通过 Gateway API 注入会话历史
        import requests

        gateway_url = self.config.get("gateway_url")
        for session in session_history:
            requests.post(
                f"{gateway_url}/api/sessions/import",
                json=session
            )
```

### 5. 集成到 BaseAgent

```python
# agents/common/base.py

class BaseAgent(ABC):
    def __init__(self, config: Dict[str, Any]):
        self.config = config
        self.memory_injector = self._create_memory_injector()

    def _create_memory_injector(self) -> MemoryInjector:
        """创建该 Agent 对应的 Memory Injector"""
        # 子类可以覆盖此方法
        return None

    def prepare_test_environment(
        self,
        session_history: List[Dict[str, Any]],
        project_path: str
    ):
        """
        准备测试环境（注入记忆）

        在执行测试前调用，将会话历史注入到 Agent 的记忆系统。
        """
        if self.memory_injector:
            return self.memory_injector.inject_history(session_history, project_path)
        return None

    def cleanup_test_environment(self, project_path: str):
        """清理测试环境（移除注入的记忆）"""
        if self.memory_injector:
            self.memory_injector.cleanup(project_path)
```

### 6. 集成到 Claude Code Agent

```python
# agents/claude_code/claude_code.py

from agents.claude_code.claude_code_memory import ClaudeCodeMemoryInjector

class ClaudeCodeAgent(BaseAgent):
    def _create_memory_injector(self) -> MemoryInjector:
        """创建 Claude Code 的记忆注入器"""
        return ClaudeCodeMemoryInjector(self.config)
```

### 7. 更新测试运行流程

```python
# scripts/run_test.py

def run_task(agent, task, dataset_path):
    test_cases = task.load_test_cases(dataset_path)

    for test_case in test_cases:
        # 1. 准备环境 + 注入记忆
        agent.prepare_test_environment(
            session_history=test_case.session_history,
            project_path=test_case.project_path
        )

        # 2. 运行测试
        for question in test_case.questions:
            prompt = task.format_prompt(question)
            response = agent.execute(prompt, context)
            # ... 评估

        # 3. 清理环境
        agent.cleanup_test_environment(test_case.project_path)
```

## 实现优先级

### Phase 1: Claude Code（立即实现）

1. ✅ 实现 `ClaudeCodeMemoryInjector`
2. ✅ 创建测试项目的真实文件结构
3. ✅ 生成 Git 历史
4. ✅ 集成到测试流程

### Phase 2: 其他 Agent（后续）

- Cursor Memory Injector
- Aider Memory Injector
- OpenClaw Memory Injector

## 优势

1. **Agent 无关**：数据集格式统一，不依赖特定 Agent
2. **真实性**：注入的记忆包括真实的文件和 Git 历史
3. **可复现**：每次测试从相同的初始状态开始
4. **隔离性**：每个测试用例独立，互不影响
5. **可扩展**：添加新 Agent 只需实现新的 Injector

## 示例：完整流程

```
1. 数据集定义（通用格式）
   session_history: [
     {session_id: "s1", turns: [...]}
   ]

2. ClaudeCodeMemoryInjector 注入
   → 创建 .claude/session.json
   → 创建 src/components/ProductCard.tsx
   → 创建 Git commit "创建 ProductCard 组件"

3. Claude Code 执行
   → 读取 .claude/session.json
   → 看到项目历史
   → 回答 "ProductCard"

4. 评估
   → 对比答案
   → 计算指标

5. 清理
   → 删除 .claude/ 目录
   → 可选：保留项目文件用于调试
```

## 配置示例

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

这个设计确保了 **同一个数据集可以在所有 CLI Agent 上测试**，同时保持了每个 Agent 记忆系统的真实性！

## 清理和状态管理

### 注入前清理（推荐）

**问题**：多次运行相同测试而不清理会导致：
- Git 提交重复（历史污染）
- 测试结果错误（例如，组件计数翻倍）
- 评估结果不可重现

**解决方案**：`clean_before_inject` 配置确保干净状态：

```yaml
# configs/agents.yaml
claude_code:
  clean_before_inject: true  # ✅ 每次测试前清理现有项目
```

**行为**：
1. 注入历史前，检查项目目录是否存在
2. 如果存在，删除整个目录（包括 .git）
3. 创建新目录并注入干净的历史
4. 确保测试结果可重现

**示例**：

```bash
# 第一次运行
$ python scripts/run_test.py --agent claude_code --task c1_qa
→ Injecting memory for Claude Code at /tmp/calmb_test_project
→ Created 2 files
→ Created 3 Git commits

# 第二次运行（启用 clean_before_inject）
$ python scripts/run_test.py --agent claude_code --task c1_qa
→ Cleaning existing project at /tmp/calmb_test_project
→ Successfully cleaned up existing project
→ Injecting memory for Claude Code at /tmp/calmb_test_project
→ Created 2 files
→ Created 3 Git commits
```

### 配置选项

| 选项 | 默认值 | 说明 |
|------|--------|------|
| `create_git_history` | true | 从会话历史创建 Git 提交 |
| `create_files` | true | 创建实际的项目文件 |
| `clean_before_inject` | true | 注入前清理现有项目 |
| `cleanup_git` | false | 测试后删除 .git（节省空间） |
| `cleanup_full` | false | 测试后删除整个项目 |

### 推荐配置

**开发/调试**：
```yaml
clean_before_inject: true   # 每次运行前清理
cleanup_git: false          # 保留 Git 以便检查
cleanup_full: false         # 保留文件以便调试
```

**CI/CD**：
```yaml
clean_before_inject: true   # 确保干净状态
cleanup_full: true          # 测试后清理（节省空间）
```

**手动测试**：
```yaml
clean_before_inject: false  # 保留现有状态
cleanup_full: false         # 手动检查结果
```

### 演示脚本

运行演示查看区别：

```bash
# 查看 clean_before_inject 的效果
python scripts/demo_cleanup.py --mode both
```
