"""
风控层接口契约
==============
风险管理、仓位管理的接口定义。
由 team-lead 定义，risk-manager 实现。

修改权限: 仅 team-lead 可修改此文件
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Literal, Optional

import pandas as pd


# ============================================================
# 风控决策
# ============================================================

class RiskAction(Enum):
    """风控决策动作"""
    APPROVE = "approve"     # 通过
    REJECT = "reject"       # 拒绝
    MODIFY = "modify"       # 修改后通过


@dataclass
class RiskDecision:
    """风控检查结果"""
    action: RiskAction
    reason: str
    modified_quantity: Optional[int] = None  # action=MODIFY时的修改后数量
    rule_name: str = ""


class AlertLevel(Enum):
    """告警级别"""
    INFO = "info"
    WARNING = "warning"
    CRITICAL = "critical"


@dataclass
class RiskAlert:
    """风险告警"""
    level: AlertLevel
    rule_name: str
    message: str
    current_value: float
    threshold: float
    timestamp: str = ""


# ============================================================
# 风控检查器接口
# ============================================================

class RiskCheckerInterface(ABC):
    """风控检查器基类

    实现此接口的类可以被回测引擎在交易前后调用。
    回测引擎的集成方式:
    1. 下单前调用 pre_trade_check() → 决定是否执行订单
    2. 每日收盘后调用 post_trade_check() → 检查组合风险
    """

    @abstractmethod
    def pre_trade_check(
        self,
        order: Any,          # Order 对象
        portfolio: Any,      # Portfolio 对象
        market_data: pd.DataFrame,
    ) -> RiskDecision:
        """交易前风控检查

        在订单提交给模拟券商之前调用。

        Args:
            order: 待执行的订单
            portfolio: 当前组合状态
            market_data: 当日行情数据

        Returns:
            RiskDecision:
            - APPROVE: 订单通过，正常执行
            - REJECT: 订单被拒，不执行
            - MODIFY: 订单被修改（如缩减数量），用修改后的订单执行
        """
        ...

    @abstractmethod
    def post_trade_check(
        self,
        portfolio: Any,      # Portfolio 对象
        market_data: pd.DataFrame,
    ) -> list[RiskAlert]:
        """交易后风控检查

        每日收盘后调用，检查组合的整体风险状态。

        Args:
            portfolio: 当前组合状态
            market_data: 当日行情数据

        Returns:
            风险告警列表（可能为空）
        """
        ...


# ============================================================
# 仓位管理器接口
# ============================================================

class PositionSizerInterface(ABC):
    """仓位管理器基类

    根据信号强度、组合状态、风险指标计算下单数量。
    """

    @abstractmethod
    def calculate_size(
        self,
        ts_code: str,
        signal_strength: float,  # 0.0 ~ 1.0
        current_price: float,
        portfolio: Any,          # Portfolio 对象
        market_data: pd.DataFrame,
    ) -> int:
        """计算下单股数

        Args:
            ts_code: 股票代码
            signal_strength: 信号强度
            current_price: 当前价格
            portfolio: 当前组合状态
            market_data: 当日行情数据

        Returns:
            下单股数（必须是100的整数倍, 0表示不交易）
        """
        ...


# ============================================================
# 止损止盈接口
# ============================================================

class StopLossInterface(ABC):
    """止损接口"""

    @abstractmethod
    def should_stop(
        self,
        ts_code: str,
        entry_price: float,
        current_price: float,
        highest_since_entry: float,
        position_days: int,
        market_data: pd.DataFrame,
    ) -> bool:
        """判断是否触发止损

        Args:
            ts_code: 股票代码
            entry_price: 建仓价格
            current_price: 当前价格
            highest_since_entry: 建仓以来最高价
            position_days: 持仓天数
            market_data: 当日行情数据

        Returns:
            True 表示触发止损，应该卖出
        """
        ...

    @abstractmethod
    def get_stop_price(
        self,
        ts_code: str,
        entry_price: float,
        highest_since_entry: float,
        market_data: pd.DataFrame,
    ) -> float:
        """计算止损价格"""
        ...


class TakeProfitInterface(ABC):
    """止盈接口"""

    @abstractmethod
    def should_take_profit(
        self,
        ts_code: str,
        entry_price: float,
        current_price: float,
        position_days: int,
        market_data: pd.DataFrame,
    ) -> bool:
        """判断是否触发止盈"""
        ...


# ============================================================
# 风险报告接口
# ============================================================

@dataclass
class RiskReport:
    """风险报告"""
    report_date: str
    report_type: str  # "daily" / "weekly"

    # 组合风险指标
    total_value: float
    cash_ratio: float
    position_count: int

    # 风险指标
    var_95: float               # 95% VaR
    cvar_95: float              # 95% CVaR
    portfolio_volatility: float  # 组合波动率
    portfolio_beta: float        # 组合Beta
    max_drawdown: float          # 当前最大回撤

    # 集中度
    top1_weight: float           # 第一大持仓权重
    top5_weight: float           # 前5大持仓权重
    max_industry_weight: float   # 最大行业权重
    max_industry_name: str       # 最大行业名称

    # 告警
    alerts: list[RiskAlert] = field(default_factory=list)


class RiskReportGeneratorInterface(ABC):
    """风险报告生成器接口"""

    @abstractmethod
    def generate(
        self,
        portfolio: Any,
        market_data: pd.DataFrame,
        report_type: str = "daily",
    ) -> RiskReport:
        """生成风险报告"""
        ...


# ============================================================
# 风控规则配置 Schema
# ============================================================

@dataclass
class RiskRulesConfig:
    """风控规则默认配置

    实际值从 config/risk_rules.yaml 加载，这里定义默认值。
    """
    # 个股层面
    max_single_stock_weight: float = 0.20    # 单股最大仓位 20%
    max_single_day_buy: float = 0.10         # 单日单股最大买入 10%
    exclude_st: bool = True                  # 排除 ST
    exclude_limit_up_buy: bool = True        # 涨停不追买
    new_stock_wait_days: int = 5             # 新股上市等待天数

    # 组合层面
    max_industry_weight: float = 0.30        # 行业最大仓位 30%
    max_total_position: float = 0.80         # 总仓位上限 80%
    min_total_position: float = 0.00         # 总仓位下限 0%
    max_daily_trading_ratio: float = 0.30    # 单日最大交易额/总资金

    # 回撤控制
    drawdown_warning: float = -0.10          # 回撤预警线 -10%
    drawdown_stoploss: float = -0.15         # 回撤止损线 -15%

    # 市场层面
    market_crash_threshold: float = -0.05    # 大盘3日跌幅阈值
    market_crash_max_position: float = 0.30  # 大盘暴跌时最大仓位
    high_volatility_percentile: float = 0.90 # 高波动率分位数阈值
