# A股量化交易系统 - 恢复启动指南
#
# 当你中断工作后，下次启动 Claude Code 时，
# 只需把下面的恢复提示词粘贴给 Claude 即可自动恢复工作。
# ============================================================

## 使用方法

1. 在项目目录下启动 Claude Code:
   ```bash
   cd /home/cnwinds/workspace/stock-test
   claude
   ```

2. 粘贴以下恢复提示词:

---

### 恢复提示词（复制下方内容）

```
请恢复A股量化交易系统的团队工作。

项目路径: /home/cnwinds/workspace/stock-test

请执行以下恢复步骤:
1. 读取 .claude/session_state.yaml 了解当前进度
2. 读取 CLAUDE.md 了解项目上下文和已做的关键决策
3. 读取计划文件了解完整架构设计
4. 检查 git log 了解已完成的代码工作
5. 检查任务列表 (TaskList) 了解任务状态
6. 根据以上信息，重建团队 (TeamCreate)，重新 spawn 需要的 Agent
7. 将之前 "in_progress" 但未完成的任务重新分配
8. 从中断点继续推进工作

注意:
- 不要重复已完成的工作
- 优先恢复被中断的任务
- 确保与 session_state.yaml 中记录的状态一致
```

---

## 中断前的保存动作（自动执行）

每次用户请求停止前，team-lead 会自动:
1. 更新 .claude/session_state.yaml（当前阶段、进行中的任务）
2. 更新 CLAUDE.md（新的决策和发现）
3. git commit 所有已完成的代码
4. 记录各 Agent 的工作进展摘要
