# A股量化交易系统 - 项目上下文

> 此文件是所有 Agent 的共享知识库，每个 Agent 启动时必须读取此文件。
> Team Lead 负责在关键节点更新此文件。

## 项目概述

- **目标**: 构建A股日频量化交易系统，目标年化收益 >15%，最大回撤 <20%
- **当前阶段**: Phase 1 - 基础设施与数据基座（未开始）
- **迭代轮次**: 第 1 轮
- **技术栈**: Python 全栈
- **数据源**: Tushare Pro

## 架构设计

完整架构设计见: `~/.claude/plans/cached-fluttering-barto.md`

## 文件所有权（严格遵守，不要修改他人的文件）

| Agent | 负责目录 |
|-------|---------|
| team-lead | `interfaces/`, `CLAUDE.md`, `.claude/` |
| system-engineer | `src/utils/`, `src/config/`, `config/`, `tests/conftest.py`, `pyproject.toml`, `Makefile` |
| data-engineer | `src/data/`, `src/database/`, `config/data_config.yaml`, `tests/test_data/` |
| quant-researcher | `src/factors/`, `src/strategy/`, `src/signals/`, `tests/test_strategy/` |
| backtest-engineer | `src/backtest/`, `src/analysis/`, `src/visualization/`, `tests/test_backtest/` |
| risk-manager | `src/risk/`, `tests/test_risk/` |

## A股特殊规则（所有Agent必须了解）

- **T+1**: 今日买入的股票明日才能卖出
- **涨跌停**: 主板±10%，创业板/科创板±20%，北交所±30%
- **ST股票**: 涨跌停±5%，默认策略过滤ST股
- **停牌**: 停牌期间不可交易，挂单自动取消
- **印花税**: 仅卖出收取，税率千分之一
- **佣金**: 万分之2.5，最低5元
- **最小单位**: 100股（1手），下单需为100的整数倍

## 关键决策记录

（随项目推进由 team-lead 更新）

| 日期 | 决策 | 原因 |
|------|------|------|
| 2026-03-28 | 数据存储用 Parquet 分年存储 | 高压缩比、列式读取性能好 |
| 2026-03-28 | 回测引擎采用事件驱动架构 | 易扩展、接近实盘逻辑 |
| 2026-03-28 | 配置用 YAML 格式 | 人类可读、版本控制友好 |

## 接口契约摘要

详细定义见 `interfaces/` 目录，以下为核心方法签名摘要。

### DataLoader 接口 (`interfaces/data_contracts.py`)
```python
class DataLoaderInterface(ABC):
    def get_daily_bars(ts_code, start_date, end_date, adj="qfq") -> pd.DataFrame
    def get_stock_list(trade_date, exclude_st=True) -> pd.DataFrame
    def get_trade_calendar(start_date, end_date) -> pd.DataFrame
    def get_index_daily(ts_code="399300.SZ", start_date, end_date) -> pd.DataFrame
    def get_suspend_info(trade_date) -> list[str]
    def get_limit_prices(trade_date) -> pd.DataFrame  # ts_code, up_limit, down_limit
```

### BaseFactor 接口 (`interfaces/strategy_contracts.py`)
```python
class BaseFactor(ABC):
    def compute(df: pd.DataFrame) -> pd.DataFrame   # 返回原df + factor_{name} 列
    def get_description() -> str
    @property factor_column -> str  # "factor_{name}"
```

### BaseStrategy 接口 (`interfaces/strategy_contracts.py`)
```python
class BaseStrategy(ABC):
    def generate_signals(daily_data, trade_date, stock_pool) -> pd.DataFrame
    # 信号 DataFrame: ts_code, trade_date, signal(-1/0/1), strength(0~1)
    def get_required_factors() -> list[str]
    def get_description() -> str
```

### RiskChecker 接口 (`interfaces/risk_contracts.py`)
```python
class RiskCheckerInterface(ABC):
    def pre_trade_check(order, portfolio, market_data) -> RiskDecision
    # RiskDecision: action(approve/reject/modify), reason, modified_quantity
    def post_trade_check(portfolio, market_data) -> list[RiskAlert]
    # RiskAlert: level(info/warning/critical), rule_name, message, current_value, threshold
```

### PositionSizer 接口 (`interfaces/risk_contracts.py`)
```python
class PositionSizerInterface(ABC):
    def calculate_size(ts_code, signal_strength, current_price, portfolio, market_data) -> int
    # 返回股数，100的整数倍
```

### 回测引擎接口 (`interfaces/backtest_contracts.py`)
```python
class BacktestEngineInterface(ABC):
    def run(strategy, start_date, end_date, initial_capital=1_000_000, benchmark="399300.SZ") -> BacktestResult

# BacktestResult 包含: equity_curve, benchmark_curve, daily_returns, trades, metrics
```

## 当前进度

- [ ] Phase 1: 基础设施 & 数据基座
- [ ] Phase 2: 策略研究 & 开发
- [ ] Phase 3: 回测框架
- [ ] Phase 4: 策略验证 & 优化
- [ ] Phase 5: 风控集成
- [ ] Phase 6: 复盘讨论 & 进化

## 已知问题 & 待解决

（随项目推进更新）
