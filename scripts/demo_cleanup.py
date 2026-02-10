#!/usr/bin/env python3
"""
Demonstration script showing the clean_before_inject feature

This script demonstrates how the framework handles existing project directories
when running tests multiple times.
"""

import sys
import subprocess
from pathlib import Path

# Add project root to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from agents.claude_code.claude_code_memory import ClaudeCodeMemoryInjector


def check_project_state(project_path: str):
    """Check and display the current state of the project"""
    project_dir = Path(project_path)

    print(f"\n{'='*70}")
    print(f"Project State: {project_path}")
    print(f"{'='*70}")

    if not project_dir.exists():
        print("❌ Project does not exist")
        return

    print("✅ Project exists")

    # Check Git
    git_dir = project_dir / ".git"
    if git_dir.exists():
        print("✅ Git repository exists")

        # Show commit count
        try:
            result = subprocess.run(
                ["git", "rev-list", "--count", "HEAD"],
                cwd=project_dir,
                capture_output=True,
                text=True
            )
            if result.returncode == 0:
                commit_count = result.stdout.strip()
                print(f"   → {commit_count} commits")

                # Show commit log
                result = subprocess.run(
                    ["git", "log", "--oneline", "--all"],
                    cwd=project_dir,
                    capture_output=True,
                    text=True
                )
                if result.returncode == 0:
                    commits = result.stdout.strip().split('\n')
                    for commit in commits[:5]:  # Show first 5 commits
                        print(f"   → {commit}")
                    if len(commits) > 5:
                        print(f"   → ... and {len(commits) - 5} more")
        except Exception as e:
            print(f"   ⚠ Could not read Git log: {e}")
    else:
        print("❌ Git repository does not exist")

    # Check files
    if project_dir.exists():
        files = list(project_dir.rglob("*.tsx"))
        print(f"✅ Found {len(files)} .tsx files:")
        for f in files:
            rel_path = f.relative_to(project_dir)
            print(f"   → {rel_path}")


def demo_with_cleanup():
    """Demo: Multiple runs with clean_before_inject=True"""
    print("\n" + "="*70)
    print("DEMO: Multiple runs with clean_before_inject=True")
    print("="*70)

    project_path = "/tmp/calmb_demo_clean"

    # Sample session history
    session_history = [
        {
            "session_id": "s1",
            "date": "2026-01-15",
            "turns": [
                {
                    "role": "user",
                    "content": "Add ProductList component"
                },
                {
                    "role": "agent",
                    "content": "I created the ProductList component.",
                    "tool_calls": [{"tool": "write", "file": "src/components/ProductList.tsx"}],
                    "files_modified": ["src/components/ProductList.tsx"]
                }
            ]
        },
        {
            "session_id": "s2",
            "date": "2026-01-20",
            "turns": [
                {
                    "role": "user",
                    "content": "Add ProductCard component"
                },
                {
                    "role": "agent",
                    "content": "I created the ProductCard component.",
                    "tool_calls": [{"tool": "write", "file": "src/components/ProductCard.tsx"}],
                    "files_modified": ["src/components/ProductCard.tsx"]
                }
            ]
        }
    ]

    config = {
        "create_git_history": True,
        "create_files": True,
        "clean_before_inject": True  # ← Key setting!
    }

    injector = ClaudeCodeMemoryInjector(config)

    # First run
    print("\n📍 FIRST RUN:")
    check_project_state(project_path)
    injector.inject_history(session_history, project_path)
    check_project_state(project_path)

    # Second run (should clean and recreate)
    print("\n📍 SECOND RUN (with clean_before_inject=True):")
    injector.inject_history(session_history, project_path)
    check_project_state(project_path)

    print("\n✅ Result: Clean state maintained across runs!")


def demo_without_cleanup():
    """Demo: Multiple runs with clean_before_inject=False"""
    print("\n" + "="*70)
    print("DEMO: Multiple runs with clean_before_inject=False (Old Behavior)")
    print("="*70)

    project_path = "/tmp/calmb_demo_noclean"

    # Sample session history
    session_history = [
        {
            "session_id": "s1",
            "date": "2026-01-15",
            "turns": [
                {
                    "role": "agent",
                    "content": "I created the ProductList component.",
                    "tool_calls": [{"tool": "write"}],
                    "files_modified": ["src/components/ProductList.tsx"]
                }
            ]
        }
    ]

    config = {
        "create_git_history": True,
        "create_files": True,
        "clean_before_inject": False  # ← Disabled!
    }

    injector = ClaudeCodeMemoryInjector(config)

    # First run
    print("\n📍 FIRST RUN:")
    check_project_state(project_path)
    injector.inject_history(session_history, project_path)
    check_project_state(project_path)

    # Second run (will create duplicate commits!)
    print("\n📍 SECOND RUN (with clean_before_inject=False):")
    injector.inject_history(session_history, project_path)
    check_project_state(project_path)

    print("\n⚠️ Result: Git history polluted with duplicate commits!")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description="Demo cleanup behavior")
    parser.add_argument(
        "--mode",
        choices=["with-cleanup", "without-cleanup", "both"],
        default="both",
        help="Which demo to run"
    )

    args = parser.parse_args()

    if args.mode in ["with-cleanup", "both"]:
        demo_with_cleanup()

    if args.mode in ["without-cleanup", "both"]:
        demo_without_cleanup()

    print("\n" + "="*70)
    print("Demo complete!")
    print("="*70)
