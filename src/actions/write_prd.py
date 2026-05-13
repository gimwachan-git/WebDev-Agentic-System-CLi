from metagpt.actions import Action
from metagpt.logs import logger


PRD_PROMPT_TEMPLATE = """你是一名资深产品经理。请根据下面的用户需求，输出一份结构完整的产品需求文档（PRD），使用中文 Markdown 格式。

# 用户原始需求
{requirement}

# 输出要求
严格按照以下 6 个 section 输出，section 标题必须完全一致，不要增加或减少：

## 1. 项目概述
（一段话说明产品定位、目标用户、核心价值）

## 2. 用户故事
（用 "作为...，我希望...，以便..." 的格式列 5-8 条，覆盖主流程）

## 3. 功能列表
（用表格列出每个功能：| 编号 | 功能名 | 描述 | 优先级(P0/P1/P2) |）

## 4. 非功能需求
（性能、安全、可用性、合规等约束，分小标题列出）

## 5. 关键业务规则
（边界条件和业务约束，列点形式）

## 6. 验收标准
（MVP 上线必须满足的可验证条件，列点形式）

# 输出
现在开始输出 PRD（直接输出 Markdown，不要任何前置说明、不要代码块包裹）：
"""


class WritePRD(Action):
    name: str = "WritePRD"

    async def run(self, requirement: str) -> str:
        prompt = PRD_PROMPT_TEMPLATE.format(requirement=requirement)
        logger.info(f"[WritePRD] 收到需求: {requirement[:80]}...")
        prd = await self._aask(prompt)
        return prd.strip()
