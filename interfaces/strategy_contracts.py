"""
策略层接口契约
==============
所有因子和策略必须遵循此文件中定义的接口。
由 team-lead 定义，quant-researcher 实现。

修改权限: 仅 team-lead 可修改此文件
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass
from enum import Enum
from typing import Any, Optional

import pandas as pd


# ============================================================
# 信号定义
# ============================================================

class SignalDirection(Enum):
    """交易信号方向"""
    LONG = 1       # 买入信号
    NEUTRAL = 0    # 无信号
    SHORT = -1     # 卖出信号


@dataclass
class SignalSchema:
    """信号 DataFrame Schema

    信号 DataFrame 必须包含以下列:
    - ts_code: str, 股票代码
    - trade_date: str, 信号日期 YYYYMMDD
    - signal: int, 信号方向 (-1, 0, 1)
    - strength: float, 信号强度 (0.0 ~ 1.0)
    """
    REQUIRED_COLUMNS = [
        "ts_code",      # str: 股票代码
        "trade_date",   # str: 信号日期 YYYYMMDD
        "signal",       # int: -1(卖出), 0(无), 1(买入)
        "strength",     # float: 信号强度 0.0 ~ 1.0
    ]
    OPTIONAL_COLUMNS = [
        "reason",       # str: 信号理由描述
        "factor_values", # dict: 触发信号的因子值
    ]


# ============================================================
# 因子基类接口
# ============================================================

class BaseFactor(ABC):
    """因子基类

    所有因子必须继承此类并实现 compute 方法。

    命名约定:
    - 因子名称: 类名 (如 Momentum20D)
    - 输出列名: factor_{因子名小写} (如 factor_momentum_20d)

    使用示例:
        factor = Momentum20D(window=20)
        result = factor.compute(daily_data)
        # result 包含原始数据列 + factor_momentum_20d 列
    """

    def __init__(self, name: str, **params: Any):
        self.name = name
        self.params = params

    @property
    def factor_column(self) -> str:
        """因子输出列名"""
        return f"factor_{self.name}"

    @abstractmethod
    def compute(self, df: pd.DataFrame) -> pd.DataFrame:
        """计算因子值

        Args:
            df: 日线行情 DataFrame，符合 DailyBarSchema

        Returns:
            原始 df 加上因子列 (self.factor_column)
            因子列的值应当已经过标准化处理

        Notes:
            - 因子值中不应有 inf，用 NaN 替代
            - 计算窗口期内的 NaN 是正常的
            - 应对停牌/涨跌停数据做适当处理
        """
        ...

    @abstractmethod
    def get_description(self) -> str:
        """返回因子的文字描述"""
        ...

    def validate_output(self, df: pd.DataFrame) -> bool:
        """校验因子输出是否合规"""
        if self.factor_column not in df.columns:
            return False
        if df[self.factor_column].isin([float("inf"), float("-inf")]).any():
            return False
        return True


# ============================================================
# 策略基类接口
# ============================================================

class BaseStrategy(ABC):
    """策略基类

    所有策略必须继承此类并实现 generate_signals 方法。

    策略职责:
    1. 利用因子计算交易信号
    2. 信号必须考虑 A股特殊规则
    3. 输出标准化的信号 DataFrame

    使用示例:
        strategy = MomentumStrategy(top_n=10)
        signals = strategy.generate_signals(data)
        # signals 是符合 SignalSchema 的 DataFrame
    """

    def __init__(self, name: str, **params: Any):
        self.name = name
        self.params = params

    @abstractmethod
    def generate_signals(
        self,
        daily_data: pd.DataFrame,
        trade_date: str,
        stock_pool: Optional[list[str]] = None,
    ) -> pd.DataFrame:
        """生成交易信号

        Args:
            daily_data: 日线行情数据，包含足够的历史窗口
            trade_date: 信号日期 YYYYMMDD（T日）
            stock_pool: 股票池，None 表示全市场

        Returns:
            符合 SignalSchema 的 DataFrame
            注意: 信号在T日生成，实际交易在T+1日

        Notes:
            - 必须过滤涨跌停股票（涨停不发买入信号）
            - 必须过滤 ST 股票（默认行为，可配置）
            - 必须过滤停牌股票
        """
        ...

    @abstractmethod
    def get_required_factors(self) -> list[str]:
        """返回策略所需的因子列表"""
        ...

    @abstractmethod
    def get_description(self) -> str:
        """返回策略的文字描述"""
        ...

    def get_config(self) -> dict:
        """返回策略当前配置"""
        return {"name": self.name, "params": self.params}
