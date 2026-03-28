# A股量化交易系统

## 快速开始

```bash
# 1. 安装依赖
make install

# 2. 配置 Tushare Pro Token
cp config/secrets.yaml.example config/secrets.yaml
# 编辑 secrets.yaml 填入你的 token

# 3. 运行测试
make test

# 4. 采集数据
make collect-data

# 5. 运行回测
make backtest-smoke
```

## 项目结构

```
src/
├── data/       # 数据采集与加载 (data-engineer)
├── database/   # 数据存储 (data-engineer)
├── factors/    # 因子库 (quant-researcher)
├── strategy/   # 交易策略 (quant-researcher)
├── signals/    # 信号生成 (quant-researcher)
├── backtest/   # 回测引擎 (backtest-engineer)
├── analysis/   # 绩效分析 (backtest-engineer)
├── risk/       # 风控模块 (risk-manager)
└── utils/      # 工具函数 (system-engineer)
```

## 命令参考

| 命令 | 说明 |
|------|------|
| `make install` | 安装项目依赖 |
| `make test` | 运行全部测试 |
| `make lint` | 代码风格检查 |
| `make backtest-smoke` | 回测冒烟测试 |
| `make data-quality` | 数据质量报告 |

## Agent 团队命令（Claude Code 中使用）

| 命令 | 说明 |
|------|------|
| `/quant-resume` | 恢复所有 Agent，从中断点继续工作 |
| `/quant-status` | 查看当前阶段进度和任务状态 |
| `/quant-stop` | 保存状态并优雅关闭所有 Agent |
