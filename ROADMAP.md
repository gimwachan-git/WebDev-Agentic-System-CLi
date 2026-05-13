# 开发路线图

> Milestone 排序原则：**按 ROI 排序，不按 README 的"四阶段"顺序排**。
>
> README 描绘的"设计→开发→测试→部署"四阶段闭环是营销叙事，工程上**应该先把单阶段做扎实再加阶段**。一个产出质量不稳的 PM+Architect 上面叠 Coder，只会让坏 PRD 生出坏代码，更难调试。
>
> 工作量标签：**S** (1-2 小时) / **M** (半天-1天) / **L** (2-3 天) / **XL** (1 周+)

---

## M1 — Reviewer 评审循环 🔥 (ROI 最高，强烈推荐先做)

**目标**：在 PM 和 Architect 各自的输出后加一道自动评审，发现结构缺失/内容浅薄时**自动打回重写**，无需人工介入。

**为什么先做这个**：本地 14B 模型的单次输出质量天花板低。Reviewer 循环可以用**多次廉价生成 + 自动校验**逼近一次昂贵生成的质量，**这是本地模型路线最关键的杠杆**。

**关键产出**：
- `src/roles/reviewer.py` — Reviewer Role，`_watch` PM 和 Architect 的输出
- `src/actions/review_doc.py` — Action，按 checklist 检查文档（section 完整性、表格规范性、最小数量约束）
- `src/actions/revise_doc.py` — 让 PM/Architect 在 review 失败时重写的 Action
- `main.py` 的 `n_round` 提升到 8+
- 防死循环机制：每个文档最多 review 2 轮，第 3 轮强制通过

**验收标准**：
- [ ] 给一个故意残缺的 PRD（缺 section 3），Reviewer 能识别并触发重写
- [ ] 重写后的 PRD 通过 review
- [ ] 死循环防护生效——人为构造永远不通过的输出，3 轮后退出
- [ ] `workspace/` 留下每轮 review 反馈文件，便于人工排查

**依赖**：无

**工作量**：M

**风险**：MetaGPT 的 Message 流和 `_watch` 机制在多轮往返时容易"过度触发"——一个 Action 输出引发 N 个 Role 同时响应。需要小心设计 cause_by 链路。

---

## M2 — 人工审核闸门 + 错误恢复

**目标**：在 PM 输出 PRD 后**暂停**，等人工编辑/批准 `workspace/prd.md`，再触发 Architect。同时给 Ollama 调用加 retry。

**为什么排第二**：M1 解决"自动质量底线"，M2 解决"人工把控天花板"。两者互补。

**关键产出**：
- `main.py` 把 `team.run(n_round=...)` 拆成两段：先跑 PM，停下，等用户按 Enter，再跑 Architect
- 提供 `--no-pause` flag 用于无人值守批跑
- Ollama 调用包一层 retry（指数退避，最多 3 次）
- 失败时把已完成的中间产物保留在 `workspace/`，下次可以 `--resume`

**验收标准**：
- [ ] 默认模式下，PM 写完后 CLI 输出 "请检查 workspace/prd.md，编辑后按 Enter 继续"
- [ ] 用户修改 prd.md 后继续，Architect 看到的是修改后的版本（不是 PM 原始输出）
- [ ] `ollama serve` 中途 kill，重启后 `--resume` 能从断点继续
- [ ] `--no-pause` 跑通端到端，行为与现状一致

**依赖**：M1（可选，不强依赖）

**工作量**：M

**风险**：MetaGPT 的 Environment 不是天然支持"暂停-恢复"的，要么 hack `team.run` 的内部循环，要么把流水线拆成两次 `team.run` 调用。后者更干净。

---

## M3 — Coder Role（前端 + 后端代码生成）

**目标**：基于 PRD + 架构文档，生成一个可运行的项目骨架（前端 React/Vue + 后端 FastAPI/Express + 数据库迁移脚本）。

**为什么排第三**：这是 README 的"阶段二"，是用户最想看到的"AI 自动开发"环节。但**必须先有 M1 的评审循环**，否则坏 PRD 会让 Coder 产出一坨垃圾，浪费 token。

**关键产出**：
- `src/roles/backend_engineer.py` + `BackendCode` Action — 输出后端项目目录
- `src/roles/frontend_engineer.py` + `FrontendCode` Action — 输出前端项目目录
- `src/roles/db_engineer.py` + `WriteDBSchema` Action — 输出 SQL 迁移文件
- 输出目录改为 `workspace/<project-slug>/{backend,frontend,db}/`
- 沙箱执行：用 Docker 把生成的代码跑一遍 `npm install && npm run build` / `pip install && pytest`，捕获错误反馈给 Coder 自我修正

**验收标准**：
- [ ] 给一个 "todo SaaS" 需求，跑完后 `workspace/todo-saas/backend/` 能 `uvicorn main:app` 起来
- [ ] `workspace/todo-saas/frontend/` 能 `npm run dev` 起来
- [ ] 数据库迁移脚本能 `alembic upgrade head` 成功
- [ ] Coder 至少能自我修正一次语法错误

**依赖**：M1（强依赖）、M2（可选）

**工作量**：XL

**风险**：
- 本地 14B 模型生成大块代码的能力**显著弱于** Claude Sonnet / GPT-4。这个 milestone 是真正暴露"本地模型能力上限"的地方
- 沙箱执行涉及 Docker 编排，会显著拉高项目复杂度。考虑用 E2B / 现成沙箱 SaaS 替代

---

## M4 — Tester + Manager 三角闭环

**目标**：实现 README "阶段三"的 Tester 写测试 + Reviewer 找 Bug + Manager 决策的三角循环。

**关键产出**：
- `src/roles/tester.py` — 基于 PRD 自动生成单元测试 + 集成测试
- `src/roles/code_reviewer.py` — 在生成的代码里找安全漏洞和逻辑 bug
- `src/roles/manager.py` — 综合 Tester + Reviewer 输出，决定"通过 / 打回 Coder 重写"
- LangGraph 形态的状态机控制（这里 LangGraph 终于派上用场了，因为状态分支多）

**验收标准**：
- [ ] 给一段故意有 SQL 注入漏洞的代码，Reviewer 能识别
- [ ] Tester 生成的测试能在 Docker 沙箱里执行并报错率正常
- [ ] Manager 决策日志可追溯（每个决策有理由）

**依赖**：M3（强依赖）

**工作量**：XL

**风险**：这是 MetaGPT 的弱项。MetaGPT 的 watch 机制不擅长"多输入条件 → 单决策节点"。强行做会导致 Role 之间消息流混乱。建议这个 milestone 直接引入 LangGraph 重写编排层，MetaGPT 只保留 Action 单元——这会是一次架构层面的重构。

---

## M5 — Deployment Agent

**目标**：把通过 M4 的代码包装成可部署单元。

**关键产出**：
- `src/roles/devops.py` + Actions
- 生成 `Dockerfile` + `docker-compose.yml`
- 生成 GitHub Actions workflow（build / test / deploy 三阶段）
- 可选：调用云平台 SDK（Vercel / Cloud Run / Fly.io）触发实际部署

**验收标准**：
- [ ] 生成的 Dockerfile 能 `docker build` 成功
- [ ] `docker-compose up` 起得来整个栈
- [ ] CI workflow 在 GitHub Actions 上能跑过

**依赖**：M4（强依赖）

**工作量**：L

**风险**：实际部署涉及真实云账户和 credential，**建议默认只生成配置文件，不真实执行部署**。

---

## M6 — 多 LLM Backend 选择器

**目标**：让不同阶段用不同 backend（比如评审用 Claude Opus、Coder 用本地 qwen-coder、PM 用 Claude Sonnet）。

**为什么排靠后**：单一 backend 跑通之前，多 backend 是过度工程。等 M3 开始捉襟见肘时再做。

**关键产出**：
- `config/config2.yaml` 改为支持"按 Role 名 / 按 Action 类型"指定 backend
- `src/llm/router.py` 在 Action 调用 `_aask` 前选择对应的 LLM 实例

**验收标准**：
- [ ] PM 和 Architect 可以指定不同模型
- [ ] 缺省回退到全局 default 配置

**依赖**：无（可以独立做，但收益要等其他 milestone 才显现）

**工作量**：S

---

## M7 — 观测、日志、追踪

**目标**：跑一次能知道每个 Role 花了多少 token、多少秒、调了几次 LLM。

**为什么不在 M1**：早期开发用 print + log 文件就够。等 milestone 数量上来 + 真实用户跑起来再加。

**关键产出**：
- 接入 OpenTelemetry / LangSmith / MetaGPT 自带的 logger
- 每次运行产出 `workspace/<run-id>/trace.json`
- 简单的 CLI 命令 `python -m src.tools.show_trace <run-id>` 打印汇总

**验收标准**：
- [ ] 跑一次后能看到每个 Role 的 token 和耗时
- [ ] 失败 run 的 trace 能定位到哪个 LLM 调用挂的

**依赖**：无

**工作量**：S

---

## 给你的诚实建议

**如果你只能选一个 milestone 做**：**M1**。它能用最小工作量把现有系统的产出质量提升一档。

**如果你想完整实现 README 的四阶段**：意味着至少要走完 M1+M2+M3+M4+M5 = 一个人 3-4 周全职。**这超出了"个人副项目"的合理规模**。要么接受是 demo，要么招人/找团队。

**如果你只是想学多 Agent 编排**：做完 M1 就够了。后续的 M3/M4 投入产出比对学习目标而言会迅速下降。

**真正的成本陷阱不是代码，是 LLM 推理时间**：本地 14B 模型在 M1 Mac 上一次 PRD 生成可能要 30-60 秒。一次 M3 的 Coder 跑可能 5-10 分钟。开发期间反复跑 100 次，时间成本非常显眼。**强烈建议开发期切到 Claude API**，跑通逻辑后再换回本地模型做最终演示。
