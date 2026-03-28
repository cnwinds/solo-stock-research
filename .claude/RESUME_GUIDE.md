# A股量化交易系统 - 恢复启动指南

## 自定义命令（在 Claude Code 中直接输入）

| 命令 | 作用 |
|------|------|
| `/quant-resume` | 恢复所有 Agent 团队，从中断点继续工作 |
| `/quant-status` | 查看当前阶段进度和任务状态 |
| `/quant-stop` | 保存状态并优雅关闭所有 Agent |

## 使用方法

```bash
# 1. 进入项目目录并启动 Claude Code
cd /home/cnwinds/workspace/stock-test
claude

# 2. 直接输入命令恢复工作
/quant-resume
```

## 中断前的保存动作（自动执行）

每次用户请求停止前，team-lead 会自动:
1. 更新 `.claude/session_state.yaml`（当前阶段、进行中的任务）
2. 更新 `CLAUDE.md`（新的决策和发现）
3. `git commit` 所有已完成的代码
4. 关闭所有 Agent（SendMessage shutdown_request）
