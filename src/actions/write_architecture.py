from metagpt.actions import Action
from metagpt.logs import logger


ARCH_PROMPT_TEMPLATE = """你是一名资深软件架构师。请根据下面的 PRD，输出一份技术架构设计文档，使用中文 Markdown 格式。

# 输入 PRD
{prd}

# 输出要求
严格按照以下 6 个 section 输出，section 标题必须完全一致：

## 1. 技术栈选型
（前端、后端、数据库、缓存、消息队列、部署平台。每项说明选型理由，一两句话即可）

## 2. 系统架构图（文字描述）
（用文字 + ASCII 框图描述：客户端→网关→服务→数据层 的整体结构。不要画 SVG）

## 3. 核心模块划分
（用表格：| 模块名 | 职责 | 依赖模块 |）

## 4. 数据模型设计
（核心数据表/集合，每张表用如下格式：
### 表名
- 字段名 | 类型 | 说明
列出主要字段和外键关系）

## 5. API 接口设计
（列出关键 RESTful 接口，格式：
- `METHOD /path` — 描述。请求体关键字段；响应关键字段
覆盖主流程 8-15 个接口）

## 6. 关键风险与权衡
（架构层面的潜在问题和取舍，列点形式）

# 输出
现在开始输出架构文档（直接输出 Markdown，不要任何前置说明、不要代码块包裹）：
"""


class WriteArchitecture(Action):
    name: str = "WriteArchitecture"

    async def run(self, prd: str) -> str:
        prompt = ARCH_PROMPT_TEMPLATE.format(prd=prd)
        logger.info(f"[WriteArchitecture] 基于 PRD 生成架构（PRD 长度 {len(prd)} 字符）")
        arch = await self._aask(prompt)
        return arch.strip()
