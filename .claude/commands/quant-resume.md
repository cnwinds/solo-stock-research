$ARGUMENTS
# 可选参数: phase 编号 (1-6)，不传则自动从 session_state.yaml 读取

请恢复「A股量化交易系统」的 Agent Team 开发工作。

## 恢复步骤（严格按顺序执行）

### 1. 读取项目状态（并行读取以下文件）
- `CLAUDE.md` — 项目上下文、文件所有权、A股规则、接口契约摘要、关键决策
- `.claude/session_state.yaml` — 当前阶段、任务进度、上次中断信息
- `.claude/plans/cached-fluttering-barto.md` — 完整6阶段架构设计方案（如果存在）

### 2. 检查代码状态
- 运行 `git log --oneline -20` 查看最近提交
- 运行 `git status` 检查未提交修改
- 用 Glob 快速扫描 `src/**/*.py` 看哪些模块已有实质代码（不只是 __init__.py）

### 3. 检查任务列表
使用 `TaskList` 查看所有任务状态，分为:
- ✅ completed — 不要重复
- 🔄 in_progress — 被中断的，需重新分配
- ⏳ pending — 等待启动的

### 4. 重建团队
```
TeamCreate(team_name="stock-quant", description="A股量化交易系统开发团队")
```

### 5. 根据当前阶段 spawn Agent

每个 Agent spawn 时，读取对应的提示词文件作为 system prompt 的一部分:

**Phase 1 — 基础设施与数据基座:**
同时 spawn 两个 Agent:
- `system-engineer`: 读取 `.claude/agent_prompts/system-engineer.md` 作为提示词
- `data-engineer`: 读取 `.claude/agent_prompts/data-engineer.md` 作为提示词

**Phase 2+3 — 策略研究 + 回测框架 (可并行):**
同时 spawn 两个 Agent:
- `quant-researcher`: 读取 `.claude/agent_prompts/quant-researcher.md`
- `backtest-engineer`: 读取 `.claude/agent_prompts/backtest-engineer.md`

**Phase 4 — 策略验证与优化:**
同时 spawn 三个 Agent:
- `backtest-engineer`: 读取 `.claude/agent_prompts/backtest-engineer.md`
- `quant-researcher`: 读取 `.claude/agent_prompts/quant-researcher.md`
- `risk-manager`: 读取 `.claude/agent_prompts/risk-manager.md`

**Phase 5 — 风控集成:**
同时 spawn 两个 Agent:
- `risk-manager`: 读取 `.claude/agent_prompts/risk-manager.md`
- `backtest-engineer`: 读取 `.claude/agent_prompts/backtest-engineer.md`

**Phase 6 — 复盘讨论:**
spawn 全部 5 个 Agent，全员参与复盘讨论。

### 6. 创建/恢复任务
- 如果 TaskList 中已有任务，将被中断的 in_progress 任务重新分配给对应 Agent
- 如果 TaskList 为空（首次中断后任务丢失），根据 session_state.yaml 重新创建当前阶段的任务
- 参考架构设计方案中对应 Phase 的任务分解表

### 7. 开始工作
- 你作为 team-lead，协调全局，不直接写代码
- Agent 先提交计划，你审批后才执行
- 每个任务完成后更新 `.claude/session_state.yaml`
- 每个 Phase 的质量门控由你执行
- 每个 Phase 完成后更新 `CLAUDE.md` 并 git commit

## 注意事项
- 严格遵守文件所有权规则（见 CLAUDE.md）
- 不要重复已完成的工作
- 如果 $ARGUMENTS 指定了 phase 编号，直接跳到该 phase
- 如果某 Agent 的代码已实现但测试未通过，优先修复而非重写
