# WebDev-Agentic-System — MVP 运行说明

本 MVP **仅实现了 README.md 中"阶段一"**：自然语言需求 → PRD + 架构文档。
阶段二（多角色协同编码）、阶段三（评审）、阶段四（部署）**尚未实现**，需要后续迭代。

## 现状

- 技术栈：MetaGPT 0.8.2 + Ollama（本地模型）+ Python 3.11
- 实现的角色：
  - `ProductManager`（src/roles/product_manager.py）→ 输出 `workspace/prd.md`
  - `Architect`（src/roles/architect.py）→ 输出 `workspace/architecture.md`
- 编排：MetaGPT `Team` + 消息订阅（Architect `_watch` PM 的输出）

## 跑通前需要做的事

### 1. 启动 Ollama 并拉模型

Ollama 当前没运行。开一个独立终端：

```bash
ollama serve
```

再开一个终端拉模型（推荐 qwen2.5-coder:14b，约 9GB；首次拉取需 5-15 分钟）：

```bash
ollama pull qwen2.5-coder:14b
```

如果显存/磁盘紧张，可改用更小的：

```bash
ollama pull qwen2.5-coder:7b
# 然后修改 config/config2.yaml 里的 model 字段
```

### 2. 运行

依赖已用 uv 装好。在项目根目录：

```bash
uv run python main.py "做一个待办事项 SaaS，支持团队协作、标签分类和到期提醒"
```

成功后：

```
workspace/
├── prd.md           # 6 个 section 的 PRD
└── architecture.md  # 6 个 section 的架构文档
```

## 可验证的成功标准

跑完后检查 `workspace/prd.md`：
- 包含 6 个 `## N. ` 一级 section
- "功能列表"是 Markdown 表格
- "用户故事"至少 5 条

`workspace/architecture.md`：
- 包含 6 个 `## N. ` 一级 section
- "API 接口设计"至少 8 条
- "数据模型设计"含表/字段

## 已知局限（必须直说）

1. **本地小模型的输出质量明显低于 GPT-4 / Claude。** 7B/14B 模型可能：
   - 偶尔不遵守 section 标题约束
   - 表格格式错位
   - 需求拆解不够深
   如果对产出质量不满意，把 `config/config2.yaml` 里 `api_type` 改为 `openai`/`claude` + 对应配置即可。

2. **n_round=3 是经验值。** 如果输出截断或角色未触发，调高 `main.py` 里的 `n_round`。

3. **没有人工审核闸门。** README 阶段一里提到的"暂停等人类确认"未实现——这是 LangGraph 擅长的、MetaGPT 较弱的能力。如果需要，下一步迭代再加。

4. **没有重试 / 错误恢复。** Ollama 中途崩了任务就挂了。生产用法请加。

## 项目结构

```
.
├── README.md                 # 你原本的架构构想（保留未动）
├── USAGE.md                  # 本文档
├── pyproject.toml            # uv 项目定义
├── main.py                   # CLI 入口
├── config/
│   └── config2.yaml          # MetaGPT 的 LLM 配置（指向 Ollama）
├── src/
│   ├── actions/
│   │   ├── write_prd.py
│   │   └── write_architecture.py
│   └── roles/
│       ├── product_manager.py
│       └── architect.py
└── workspace/                # 运行后产出 prd.md / architecture.md
```

## 下一步迭代

见 `ROADMAP.md`。简版结论：先做 **M1（Reviewer 循环）**，ROI 最高。完整 milestone 排序和"为什么这样排"的理由都在 ROADMAP。
