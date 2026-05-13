"""WebDev-Agentic-System MVP: 需求 -> PRD + 架构文档（基于 MetaGPT + 本地 Ollama）。

用法:
    uv run python main.py "做一个待办事项 SaaS，支持团队协作、标签分类和到期提醒"
"""

from __future__ import annotations

import asyncio
import sys
from pathlib import Path

from metagpt.config2 import Config
from metagpt.context import Context
from metagpt.team import Team

from src.roles.architect import Architect
from src.roles.product_manager import ProductManager


PROJECT_ROOT = Path(__file__).resolve().parent
CONFIG_PATH = PROJECT_ROOT / "config" / "config2.yaml"


async def run_pipeline(requirement: str, n_round: int = 3) -> None:
    config = Config.from_yaml_file(CONFIG_PATH)
    ctx = Context(config=config)

    team = Team(context=ctx)
    team.hire([ProductManager(context=ctx), Architect(context=ctx)])
    team.invest(investment=3.0)
    team.run_project(requirement)

    await team.run(n_round=n_round)

    workspace = PROJECT_ROOT / "workspace"
    prd_file = workspace / "prd.md"
    arch_file = workspace / "architecture.md"
    print("\n=== 完成 ===")
    print(f"PRD          : {prd_file}  ({'OK' if prd_file.exists() else '缺失'})")
    print(f"Architecture : {arch_file} ({'OK' if arch_file.exists() else '缺失'})")


def main() -> int:
    if len(sys.argv) < 2:
        print('用法: uv run python main.py "<需求描述>"', file=sys.stderr)
        return 1
    requirement = " ".join(sys.argv[1:]).strip()
    if not requirement:
        print("需求不能为空", file=sys.stderr)
        return 1
    asyncio.run(run_pipeline(requirement))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
