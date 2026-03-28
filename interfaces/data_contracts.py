"""
数据层接口契约
==============
所有数据相关模块必须遵循此文件中定义的接口和 Schema。
由 team-lead 定义，data-engineer 实现，其他 Agent 依赖。

修改权限: 仅 team-lead 可修改此文件
"""

from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from typing import Optional

import pandas as pd


# ============================================================
# DataFrame Schema 定义
# ============================================================

@dataclass(frozen=True)
class DailyBarSchema:
    """日线行情数据 Schema"""
    REQUIRED_COLUMNS = [
        "ts_code",      # str: 股票代码，格式 000001.SZ
        "trade_date",   # str: 交易日期，格式 YYYYMMDD
        "open",         # float: 开盘价
        "high",         # float: 最高价
        "low",          # float: 最低价
        "close",        # float: 收盘价
        "pre_close",    # float: 昨收价
        "change",       # float: 涨跌额
        "pct_chg",      # float: 涨跌幅(%)
        "vol",          # float: 成交量(手)
        "amount",       # float: 成交额(千元)
    ]
    OPTIONAL_COLUMNS = [
        "adj_factor",   # float: 复权因子
        "turnover_rate", # float: 换手率(%)
        "pe_ttm",       # float: 市盈率(TTM)
        "pb",           # float: 市净率
        "total_mv",     # float: 总市值(万元)
        "circ_mv",      # float: 流通市值(万元)
    ]
    INDEX = ["ts_code", "trade_date"]


@dataclass(frozen=True)
class StockInfoSchema:
    """股票基础信息 Schema"""
    REQUIRED_COLUMNS = [
        "ts_code",      # str: 股票代码
        "symbol",       # str: 股票代码(不含交易所后缀)
        "name",         # str: 股票名称
        "area",         # str: 地域
        "industry",     # str: 所属行业
        "market",       # str: 市场类型(主板/创业板/科创板)
        "list_date",    # str: 上市日期 YYYYMMDD
        "list_status",  # str: 上市状态 L-上市 D-退市 P-暂停
        "is_st",        # bool: 是否ST
    ]


@dataclass(frozen=True)
class TradeCalendarSchema:
    """交易日历 Schema"""
    REQUIRED_COLUMNS = [
        "cal_date",     # str: 日期 YYYYMMDD
        "is_open",      # int: 是否交易日 1/0
    ]


@dataclass(frozen=True)
class IndexDailySchema:
    """指数日线 Schema"""
    REQUIRED_COLUMNS = [
        "ts_code",      # str: 指数代码
        "trade_date",   # str: 交易日期 YYYYMMDD
        "close",        # float: 收盘点位
        "change",       # float: 涨跌点
        "pct_chg",      # float: 涨跌幅(%)
        "vol",          # float: 成交量
        "amount",       # float: 成交额
    ]


# ============================================================
# DataLoader 接口定义
# ============================================================

class DataLoaderInterface(ABC):
    """统一数据访问接口

    所有数据获取通过此接口进行，具体实现可以是:
    - 直接调用 Tushare API（在线模式）
    - 从本地 Parquet/SQLite 读取（离线模式）
    - 缓存优先，缓存失效时自动拉取（混合模式）
    """

    @abstractmethod
    def get_daily_bars(
        self,
        ts_code: Optional[str] = None,
        start_date: str = "",
        end_date: str = "",
        adj: str = "qfq",  # qfq前复权, hfq后复权, None不复权
    ) -> pd.DataFrame:
        """获取日线行情数据

        Args:
            ts_code: 股票代码，None 表示获取全部股票
            start_date: 开始日期 YYYYMMDD
            end_date: 结束日期 YYYYMMDD
            adj: 复权类型

        Returns:
            符合 DailyBarSchema 的 DataFrame
        """
        ...

    @abstractmethod
    def get_stock_list(
        self,
        trade_date: Optional[str] = None,
        exclude_st: bool = True,
        exclude_suspended: bool = True,
    ) -> pd.DataFrame:
        """获取股票列表

        Args:
            trade_date: 指定日期的股票列表，None 表示当前全部
            exclude_st: 是否排除 ST 股票
            exclude_suspended: 是否排除停牌股票

        Returns:
            符合 StockInfoSchema 的 DataFrame
        """
        ...

    @abstractmethod
    def get_trade_calendar(
        self,
        start_date: str = "",
        end_date: str = "",
    ) -> pd.DataFrame:
        """获取交易日历

        Returns:
            符合 TradeCalendarSchema 的 DataFrame
        """
        ...

    @abstractmethod
    def get_index_daily(
        self,
        ts_code: str = "399300.SZ",  # 默认沪深300
        start_date: str = "",
        end_date: str = "",
    ) -> pd.DataFrame:
        """获取指数日线数据

        Returns:
            符合 IndexDailySchema 的 DataFrame
        """
        ...

    @abstractmethod
    def get_suspend_info(
        self,
        trade_date: str,
    ) -> list[str]:
        """获取指定日期的停牌股票列表

        Returns:
            停牌股票代码列表
        """
        ...

    @abstractmethod
    def get_limit_prices(
        self,
        trade_date: str,
    ) -> pd.DataFrame:
        """获取指定日期的涨跌停价格

        Returns:
            DataFrame: ts_code, up_limit, down_limit
        """
        ...
