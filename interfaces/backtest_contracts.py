"""
回测层接口契约
==============
回测引擎、绩效分析的接口定义。
由 team-lead 定义，backtest-engineer 实现。

修改权限: 仅 team-lead 可修改此文件
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Optional

import pandas as pd


# ============================================================
# 事件定义
# ============================================================

class EventType(Enum):
    """回测事件类型"""
    MARKET = "market"   # 新行情数据到达
    SIGNAL = "signal"   # 策略产生信号
    ORDER = "order"     # 组合下达订单
    FILL = "fill"       # 券商成交回报


class OrderDirection(Enum):
    """订单方向"""
    BUY = "buy"
    SELL = "sell"


class OrderStatus(Enum):
    """订单状态"""
    PENDING = "pending"
    FILLED = "filled"
    PARTIALLY_FILLED = "partially_filled"
    CANCELLED = "cancelled"
    REJECTED = "rejected"


@dataclass
class Event:
    """回测事件基类"""
    type: EventType
    timestamp: str  # YYYYMMDD
    data: dict = field(default_factory=dict)


@dataclass
class Order:
    """订单"""
    ts_code: str
    direction: OrderDirection
    quantity: int           # 股数，必须是100的整数倍
    order_type: str = "market"  # market / limit
    limit_price: Optional[float] = None
    status: OrderStatus = OrderStatus.PENDING
    create_time: str = ""
    fill_time: Optional[str] = None
    fill_price: Optional[float] = None
    fill_quantity: int = 0
    commission: float = 0.0
    slippage: float = 0.0
    stamp_tax: float = 0.0
    reason: str = ""        # 下单理由


@dataclass
class Position:
    """持仓"""
    ts_code: str
    quantity: int           # 持仓股数
    avg_cost: float         # 平均成本价
    current_price: float    # 最新价
    locked_quantity: int = 0  # T+1 锁定（今日买入不可卖）
    entry_date: str = ""    # 建仓日期
    pnl: float = 0.0       # 持仓盈亏
    pnl_pct: float = 0.0   # 持仓盈亏比例

    @property
    def market_value(self) -> float:
        return self.quantity * self.current_price

    @property
    def available_quantity(self) -> int:
        """可卖数量 (总持仓 - T+1锁定)"""
        return self.quantity - self.locked_quantity


# ============================================================
# 回测结果
# ============================================================

@dataclass
class BacktestResult:
    """回测结果"""
    # 基本信息
    strategy_name: str
    start_date: str
    end_date: str
    initial_capital: float
    final_capital: float

    # 收益序列
    equity_curve: pd.Series       # 每日净值
    benchmark_curve: pd.Series    # 基准净值
    daily_returns: pd.Series      # 每日收益率
    daily_benchmark_returns: pd.Series  # 基准每日收益率

    # 交易记录
    trades: pd.DataFrame          # 所有成交记录
    orders: pd.DataFrame          # 所有订单记录

    # 持仓历史
    position_history: pd.DataFrame  # 每日持仓快照

    # 绩效指标（由 Analyzer 填充）
    metrics: dict = field(default_factory=dict)


# ============================================================
# 绩效指标 Schema
# ============================================================

@dataclass(frozen=True)
class PerformanceMetricsSchema:
    """绩效指标字典的 key 定义"""
    REQUIRED_KEYS = {
        "annual_return": "年化收益率",
        "cumulative_return": "累计收益率",
        "sharpe_ratio": "夏普比率",
        "max_drawdown": "最大回撤",
        "max_drawdown_duration": "最大回撤持续天数",
        "calmar_ratio": "Calmar比率",
        "sortino_ratio": "索提诺比率",
        "annual_volatility": "年化波动率",
        "win_rate": "胜率",
        "profit_loss_ratio": "盈亏比",
        "total_trades": "总交易次数",
        "daily_turnover": "日均换手率",
        "alpha": "Alpha(相对沪深300)",
        "beta": "Beta(相对沪深300)",
        "information_ratio": "信息比率",
    }


# ============================================================
# 回测引擎接口
# ============================================================

class BacktestEngineInterface(ABC):
    """回测引擎接口"""

    @abstractmethod
    def run(
        self,
        strategy: Any,  # BaseStrategy 实例
        start_date: str,
        end_date: str,
        initial_capital: float = 1_000_000.0,
        benchmark: str = "399300.SZ",  # 默认沪深300
    ) -> BacktestResult:
        """运行回测

        Args:
            strategy: 策略实例
            start_date: 回测起始日期 YYYYMMDD
            end_date: 回测结束日期 YYYYMMDD
            initial_capital: 初始资金
            benchmark: 基准指数代码

        Returns:
            BacktestResult 回测结果
        """
        ...


# ============================================================
# 分析器接口
# ============================================================

class AnalyzerInterface(ABC):
    """绩效分析器接口"""

    @abstractmethod
    def analyze(self, result: BacktestResult) -> dict[str, Any]:
        """分析回测结果，返回指标字典"""
        ...


class ReportGeneratorInterface(ABC):
    """报告生成器接口"""

    @abstractmethod
    def generate(
        self,
        result: BacktestResult,
        output_dir: str = "reports/backtest/",
    ) -> str:
        """生成回测报告

        Args:
            result: 回测结果
            output_dir: 输出目录

        Returns:
            报告文件路径
        """
        ...
