请在停止工作前执行以下保存操作，确保下次可以无缝恢复。

## 自动保存步骤

### 1. 更新会话状态
读取当前 TaskList，然后更新 `.claude/session_state.yaml`:
- `current_phase`: 当前所处阶段
- `phase_status`: 该阶段状态
- `last_session.ended_at`: 当前时间
- `last_session.reason`: "user_stop"
- `last_session.in_progress_tasks`: 列出所有 status=in_progress 的任务ID和名称
- `last_session.notes`: 简要描述当前工作状态

### 2. 更新 CLAUDE.md
在 CLAUDE.md 中更新:
- "当前进度" 章节的 checkbox
- "关键决策记录" 表格（如有新决策）
- "已知问题 & 待解决" 章节（如有新发现）
- "接口契约摘要" 章节（如有新定义）

### 3. Git 提交
```bash
git add -A
git commit -m "checkpoint: [当前阶段描述] - 会话保存点"
```

### 4. 关闭团队
向所有活跃的 teammate 发送 shutdown_request，等待他们确认后:
```
TeamDelete: reason="用户请求停止，已保存状态"
```

### 5. 确认
向用户报告:
- 当前进度摘要
- 被中断的任务列表
- 下次启动时使用 `/resume` 命令即可恢复
