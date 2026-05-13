# 已实现功能清单

> 状态标签的含义：
> - ✅ **已端到端验证**：跑过真实 LLM，输出符合预期
> - 🟡 **仅静态验证**：代码能 import、配置能加载、但**未跑过真实 LLM**
> - 🔴 **未实现**：见 `ROADMAP.md`
>
> 当前所有功能均为 🟡 状态——Ollama 模型未拉取，端到端从未真正跑过。这是诚实的现状。

## 1. 工程基础设施

| 功能 | 状态 | 说明 |
|---|---|---|
| Python 3.11 虚拟环境 | ✅ | `.venv/` 由 uv 创建，Python 3.11.15 |
| 依赖管理（uv + pyproject.toml） | ✅ | `uv.lock` 已生成，124+ 包锁定 |
| MetaGPT 0.8.2 集成 | ✅ | import 通过 |
| Ollama backend 配置 | 🟡 | 配置文件正确加载，未跑过真实推理 |
| Prerelease 依赖处理 | ✅ | `[tool.uv] prerelease = "allow"` 已写入 |

## 2. Agent 流水线（阶段一：需求 → 文档）

### 2.1 ProductManager Role
- **文件**：`src/roles/product_manager.py`
- **状态**：🟡
- **能力**：
  - 监听 `UserRequirement` 事件
  - 触发 `WritePRD` Action
  - 把 LLM 返回写入 `workspace/prd.md`
  - 把 PRD 内容广播给下游 Role
- **输入**：自然语言需求字符串
- **输出**：6 个 section 的 Markdown PRD（项目概述 / 用户故事 / 功能列表 / 非功能需求 / 关键业务规则 / 验收标准）

### 2.2 Architect Role
- **文件**：`src/roles/architect.py`
- **状态**：🟡
- **能力**：
  - `_watch([WritePRD])`，自动接收 PM 输出
  - 触发 `WriteArchitecture` Action
  - 把架构文档写入 `workspace/architecture.md`
- **输入**：上游 PRD（消息形式）
- **输出**：6 个 section 的 Markdown 架构文档（技术栈选型 / 系统架构图 / 核心模块 / 数据模型 / API 接口 / 关键风险）

### 2.3 WritePRD Action
- **文件**：`src/actions/write_prd.py`
- **状态**：🟡
- **关键设计**：
  - Prompt 全中文，针对 qwen 系列优化
  - 强制 6 section Markdown 结构（小模型对结构化输出遵循度更高）
  - `temperature=0.3`（在 config 中设置）

### 2.4 WriteArchitecture Action
- **文件**：`src/actions/write_architecture.py`
- **状态**：🟡
- **关键设计**：同上，并强制输出至少 8-15 个 API 接口

### 2.5 Team 编排
- **文件**：`main.py`
- **状态**：🟡
- **能力**：
  - CLI 入口：`uv run python main.py "<需求>"`
  - `n_round=3` 主循环
  - 完成后打印两个输出文件的存在性检查

## 3. 配置体系

| 配置项 | 文件 | 当前值 | 可调 |
|---|---|---|---|
| LLM 后端 | `config/config2.yaml` | `ollama` | 改 yaml 即可切 openai / claude |
| 模型 | 同上 | `qwen2.5-coder:14b` | 改 yaml |
| temperature | 同上 | `0.3` | 改 yaml |
| max_token | 同上 | `4096` | 改 yaml |
| n_round | `main.py` | `3` | 改代码 |
| 输出目录 | Role 内 `output_dir` | `workspace/` | 改代码 |

## 4. 文档

| 文档 | 用途 |
|---|---|
| `README.md` | 原始设计构想（保留未动） |
| `ARCHITECTURE.md` | 当前真实架构 |
| `FEATURES.md` | 本文档 |
| `ROADMAP.md` | 未实现功能与 milestone |
| `USAGE.md` | 运行说明与已知局限 |

## 5. 未实现的关键能力（详见 ROADMAP.md）

- 🔴 Reviewer 评审循环（M1）
- 🔴 人工审核闸门（M2）
- 🔴 Coder Role（前端/后端代码生成，M3）
- 🔴 Tester + Reviewer + Manager 三角循环（M4）
- 🔴 Deployment Agent（M5）
- 🔴 多 LLM backend 选择器（M6）
- 🔴 观测/日志/追踪（M7）

## 真正能"用"的功能 vs 写在文件里的功能

直说：
- **能立刻用的**：代码框架、配置加载、import 链路、CLI 入口骨架——这些是工程脚手架，已经在 Python 层面验证过
- **还不能用的**：所有依赖真实 LLM 调用的功能——必须先 `ollama serve` + `ollama pull` 才能跑通

把 🟡 升级到 ✅ 的方法见 `USAGE.md` 的"跑通前需要做的事"。
