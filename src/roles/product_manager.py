from pathlib import Path

from metagpt.actions import UserRequirement
from metagpt.logs import logger
from metagpt.roles import Role
from metagpt.schema import Message

from src.actions.write_prd import WritePRD


class ProductManager(Role):
    name: str = "Alice"
    profile: str = "Product Manager"
    goal: str = "把自然语言需求转化为结构化 PRD"
    constraints: str = "输出必须严格遵循 6 个 section 的 Markdown 结构"

    output_dir: Path = Path("workspace")

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.set_actions([WritePRD])
        self._watch([UserRequirement])

    async def _act(self) -> Message:
        todo = self.rc.todo
        msg = self.get_memories(k=1)[0]
        prd = await todo.run(requirement=msg.content)

        self.output_dir.mkdir(parents=True, exist_ok=True)
        out_path = self.output_dir / "prd.md"
        out_path.write_text(prd, encoding="utf-8")
        logger.info(f"[ProductManager] PRD 写入 {out_path}")

        return Message(content=prd, role=self.profile, cause_by=type(todo))
