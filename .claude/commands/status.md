检查当前项目的工作状态，不做任何修改。

## 检查步骤

### 1. 项目状态概览
- 读取 `.claude/session_state.yaml` 显示当前阶段和进度
- 读取 `CLAUDE.md` 的 "当前进度" 章节

### 2. 任务状态
使用 TaskList 显示所有任务，按状态分组:
- ✅ Completed
- 🔄 In Progress
- ⏳ Pending (unblocked)
- 🚫 Pending (blocked)

### 3. 代码状态
- `git log --oneline -10` 最近提交
- `git status` 未提交的修改
- 检查各模块是否有实质代码（不只是 __init__.py）

### 4. 团队状态
- 检查是否有活跃的团队
- 列出当前活跃的 Agent

### 5. 汇总报告
用简洁的表格形式向用户报告:
- 当前阶段 & 完成百分比
- 下一步应该做什么
- 是否有阻塞问题需要用户决策
