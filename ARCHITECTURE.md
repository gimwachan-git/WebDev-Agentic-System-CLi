# 整体架构

> 本文档描述 WebDev-Agentic-System 当前的真实架构，不是 README.md 里的最终构想。两者的差距见 `ROADMAP.md`。

## 一句话总览

用 MetaGPT 的 Role/Action/Team 抽象，把"自然语言需求 → PRD → 架构文档"这条流水线落地到本地 Ollama 模型上。当前是单线流水线，没有评审循环、没有人工闸门。

## 系统全景

```
┌──────────────────────────────────────────────────────────────────────┐
│                          main.py (CLI)                                │
│  argv → run_pipeline(requirement)                                     │
└──────────────────────────────┬───────────────────────────────────────┘
                               │ 1. 加载 config2.yaml
                               │ 2. 实例化 Team + 2 个 Role
                               │ 3. 投递初始需求
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                        MetaGPT Team / Environment                     │
│                                                                       │
│   ┌──────────────────────┐         ┌──────────────────────┐          │
│   │  ProductManager      │ msg →   │  Architect           │          │
│   │  (Role)              │ ─────▶  │  (Role)              │          │
│   │  watch:              │         │  watch:              │          │
│   │   UserRequirement    │         │   WritePRD           │          │
│   │  action:             │         │  action:             │          │
│   │   WritePRD           │         │   WriteArchitecture  │          │
│   └────────┬─────────────┘         └────────┬─────────────┘          │
│            │                                │                         │
│            ▼                                ▼                         │
│      workspace/prd.md             workspace/architecture.md           │
└──────────────────────────────┬───────────────────────────────────────┘
                               │
                               ▼
┌──────────────────────────────────────────────────────────────────────┐
│                       LLM Backend (Ollama)                            │
│   http://localhost:11434/api ▸ qwen2.5-coder:14b（可换）              │
└──────────────────────────────────────────────────────────────────────┘
```

## 数据流（端到端）

1. 用户输入需求字符串 → `main.py`
2. `main.py` 加载 `config/config2.yaml`（Path 对象，注意不能传 str），构造 `Context` 和 `Team`
3. `team.hire([ProductManager, Architect])` 注册两个 Role
4. `team.run_project(requirement)` 把需求作为 `UserRequirement` 类型的 Message 投递到 Environment
5. `team.run(n_round=3)` 启动主循环：
   - Round 1：ProductManager 看到 `UserRequirement`，触发 `WritePRD` → 输出 `prd.md` + 把 PRD 内容作为 Message 发布（cause_by=WritePRD）
   - Round 2：Architect `_watch([WritePRD])` 命中，触发 `WriteArchitecture` → 输出 `architecture.md`
   - Round 3：无新触发，自然结束

## 模块依赖

```
main.py
 ├─▶ metagpt.config2.Config       （加载 YAML 配置）
 ├─▶ metagpt.context.Context      （把 config 注入 Role）
 ├─▶ metagpt.team.Team             （编排）
 ├─▶ src.roles.product_manager.ProductManager
 │    ├─▶ metagpt.roles.Role        （基类）
 │    ├─▶ metagpt.actions.UserRequirement  （watch 的事件类型）
 │    └─▶ src.actions.write_prd.WritePRD
 │         └─▶ metagpt.actions.Action  （基类）
 └─▶ src.roles.architect.Architect
      ├─▶ metagpt.roles.Role
      ├─▶ src.actions.write_prd.WritePRD       （watch 的事件类型）
      └─▶ src.actions.write_architecture.WriteArchitecture
           └─▶ metagpt.actions.Action
```

## 关键设计决策（带"为什么"）

### 1. 为什么选 MetaGPT 单框架，不混 AutoGen + LangGraph

README 原始构想里三框架混用是过度工程化。MetaGPT 自己有完整的 Role/Action/Team SOP 体系，能覆盖 80% 的需求；后续要加状态机控制再引入 LangGraph 也来得及。先用一个框架跑通端到端，再按需扩。

### 2. 为什么用本地 Ollama 而不是 Claude/OpenAI API

用户选择。代价是输出质量天花板低于云端模型，节制 token 不是核心目的。代码层面**没有耦合 Ollama**——`config2.yaml` 改一下 `api_type` 就能切到云端。

### 3. 为什么 Prompt 全中文 + 强制 Markdown section 结构

本地 14B 模型对 JSON Schema 输出遵循率低，对编号+固定标题的 Markdown 结构遵循率更高。中文 prompt 对中文模型（qwen 系列）表现更好。详见 `src/actions/write_prd.py` 和 `write_architecture.py` 中的模板。

### 4. 为什么 Role 自己写文件而不用 Action 返回值

MetaGPT 的标准做法是 Action 返回 string、Role 把 string 包成 Message 发布。但 PRD/架构文档是流水线的**最终交付物**，需要落盘给人看。在 Role 的 `_act()` 里同时写文件 + 发 Message 是最低改动量的做法。**代价**：如果未来要做 Reviewer 循环，可能需要把"写文件"挪到独立的 SaveDocument Action 里，避免污染消息流。

### 5. 为什么 n_round=3

PM 1 轮 + Architect 1 轮 + 1 轮 buffer。如果加 Reviewer 循环，n_round 至少要拉到 8-10。

### 6. 为什么禁用 prerelease 通过 `pyproject.toml` 的 `[tool.uv]` 而不是命令行 flag

MetaGPT 0.8.x 依赖 `semantic-kernel==0.4.3.dev0`（pre-release）。在 `pyproject.toml` 里写 `prerelease = "allow"` 是声明式的、可复现的；命令行 flag 一旦换人/换机器就会断。

## 配置体系

| 配置项 | 文件 | 说明 |
|---|---|---|
| Python 版本约束 | `pyproject.toml` (`requires-python`) | 锁定 `>=3.11,<3.12`，MetaGPT 不兼容 3.13 |
| 依赖锁定 | `uv.lock` | uv 自动维护，不要手改 |
| LLM 后端 | `config/config2.yaml` | api_type / model / base_url，换 backend 改这里 |
| Prompt 模板 | `src/actions/*.py` 文件内嵌 | 不抽出来是因为它和 Action 强耦合，分开反而难维护 |

## 扩展点

如果你要加新功能，按以下顺序考虑：

### 加一个新 Role
1. 在 `src/actions/` 写一个新的 `Action` 子类，实现 `async run()`
2. 在 `src/roles/` 写一个新的 `Role` 子类，在 `__init__` 里 `set_actions([...])` 和 `_watch([...])`
3. `main.py` 的 `team.hire([...])` 里加进去

### 换 LLM backend
只改 `config/config2.yaml`。代码不需要动。

### 改 Prompt
直接改 `src/actions/<name>.py` 里的 `*_PROMPT_TEMPLATE` 常量。

### 加 Reviewer 循环（典型扩展）
- 新建 `Reviewer` Role + `ReviewArchitecture` Action
- Reviewer `_watch([WriteArchitecture])`，输出 review feedback Message
- Architect 也 `_watch([ReviewArchitecture])`，在收到 review 时重新触发 WriteArchitecture
- `n_round` 调到 8+
- 需要在 Architect 里加"是否已被审查通过"的状态，避免无限循环

## 已知架构限制

| 限制 | 影响 | 缓解 |
|---|---|---|
| 没有错误恢复 | Ollama 中途崩溃 → 整个 pipeline 挂 | M2 加 retry + checkpoint |
| 没有 Reviewer | 输出质量完全取决于单次生成 | M1 加 Reviewer 循环（ROI 最高） |
| 没有人工闸门 | 全自动跑完，无法在 PRD 阶段拦截修正 | M2 在 PM 输出后暂停等用户编辑 |
| Role 自己写文件 | 消息流和文件 IO 耦合 | 如果做 Reviewer 才需要解耦 |
| 配置硬编码模型名 | 想 A/B 测两个模型要改 YAML | 短期可接受；M6 做多 backend 选择器 |
| 没有 token / 耗时观测 | 不知道每轮花多少 | M7 加日志 |

## 不属于本系统的边界（明确划清）

- **不是 IDE / 代码编辑器**：本系统不提供交互式编辑界面，所有交互通过 CLI + 文件
- **不是 CI/CD**：不负责把生成的代码部署出去（M5 才会做）
- **不是 chat-bot**：单次 invocation 模型，没有持续会话状态
- **不是评测平台**：本身不评估自己输出的好坏（M1 的 Reviewer 是 in-flow 评审，不是离线评测）
