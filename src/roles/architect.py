from pathlib import Path

from metagpt.logs import logger
from metagpt.roles import Role
from metagpt.schema import Message

from src.actions.write_architecture import WriteArchitecture
from src.actions.write_prd import WritePRD


class Architect(Role):
    name: str = "Bob"
    profile: str = "Architect"
    goal: str = "基于 PRD 输出技术架构与 API 设计"
    constraints: str = "输出必须严格遵循 6 个 section 的 Markdown 结构"

    output_dir: Path = Path("workspace")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([WriteArchitecture])
        self._watch([WritePRD])

    async def _act(self) -> Message:
        todo = self.rc.todo
        prd_msg = self.get_memories(k=1)[0]
        arch = await todo.run(prd=prd_msg.content)

        self.output_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.output_dir / "architecture.md"
        out_path.write_text(arch, encoding="utf-8")
        logger.info(f"[Architect] 架构文档写入 {out_path}")

        return Message(content=arch, role=self.profile, cause_by=type(todo))
