"""
技术指标计算模块
================
实现常用技术指标的计算：
- MA (移动平均线)
- MACD (指数平滑异同移动平均线)
- RSI (相对强弱指数)
- KDJ (随机指标)
- BOLL (布林带)
- 量比、换手率等
"""
import pandas as pd
import numpy as np
from typing import Dict, Optional, Tuple, List
from dataclasses import dataclass


@dataclass
class IndicatorResult:
    """指标计算结果"""
    name: str
    value: float
    signal: str  # bullish/bearish/neutral
    description: str


class TechnicalIndicators:
    """技术指标计算器"""
    
    @staticmethod
    def calculate_ma(prices: pd.Series, periods: List[int] = [5, 10, 20, 60]) -> Dict[str, float]:
        """
        计算移动平均线
        
        Args:
            prices: 收盘价序列
            periods: MA周期列表
        
        Returns:
            各周期MA值的字典
        """
        result = {}
        for period in periods:
            if len(prices) >= period:
                result[f"ma{period}"] = prices.rolling(window=period).mean().iloc[-1]
            else:
                result[f"ma{period}"] = None
        return result
    
    @staticmethod
    def calculate_ema(prices: pd.Series, period: int) -> pd.Series:
        """
        计算指数移动平均线
        """
        return prices.ewm(span=period, adjust=False).mean()
    
    @staticmethod
    def calculate_macd(
        prices: pd.Series,
        fast_period: int = 12,
        slow_period: int = 26,
        signal_period: int = 9
    ) -> Dict[str, float]:
        """
        计算MACD指标
        
        Returns:
            dict: {
                "macd": DIF线,
                "signal": DEA线,
                "histogram": MACD柱状图
            }
        """
        if len(prices) < slow_period:
            return {"macd": None, "signal": None, "histogram": None}
        
        # 计算快慢EMA
        ema_fast = prices.ewm(span=fast_period, adjust=False).mean()
        ema_slow = prices.ewm(span=slow_period, adjust=False).mean()
        
        # DIF = 快线 - 慢线
        dif = ema_fast - ema_slow
        
        # DEA = DIF的9日EMA
        dea = dif.ewm(span=signal_period, adjust=False).mean()
        
        # MACD柱 = (DIF - DEA) * 2
        macd_hist = (dif - dea) * 2
        
        return {
            "macd": dif.iloc[-1],
            "signal": dea.iloc[-1],
            "histogram": macd_hist.iloc[-1]
        }
    
    @staticmethod
    def calculate_rsi(prices: pd.Series, period: int = 14) -> Optional[float]:
        """
        计算RSI指标
        
        RSI = 100 - (100 / (1 + RS))
        RS = 平均涨幅 / 平均跌幅
        """
        if len(prices) < period + 1:
            return None
        
        # 计算价格变化
        delta = prices.diff()
        
        # 分离涨跌
        gain = delta.where(delta > 0, 0)
        loss = (-delta).where(delta < 0, 0)
        
        # 计算平均涨跌幅
        avg_gain = gain.rolling(window=period).mean()
        avg_loss = loss.rolling(window=period).mean()
        
        # 计算RS
        rs = avg_gain / avg_loss
        
        # 计算RSI
        rsi = 100 - (100 / (1 + rs))
        
        return rsi.iloc[-1]
    
    @staticmethod
    def calculate_kdj(
        high: pd.Series,
        low: pd.Series,
        close: pd.Series,
        n: int = 9,
        m1: int = 3,
        m2: int = 3
    ) -> Dict[str, float]:
        """
        计算KDJ指标
        """
        if len(close) < n:
            return {"k": None, "d": None, "j": None}
        
        # 计算RSV
        lowest_low = low.rolling(window=n).min()
        highest_high = high.rolling(window=n).max()
        rsv = (close - lowest_low) / (highest_high - lowest_low) * 100
        
        # 计算K值 (RSV的M1日移动平均)
        k = rsv.ewm(span=m1, adjust=False).mean()
        
        # 计算D值 (K的M2日移动平均)
        d = k.ewm(span=m2, adjust=False).mean()
        
        # 计算J值
        j = 3 * k - 2 * d
        
        return {
            "k": k.iloc[-1],
            "d": d.iloc[-1],
            "j": j.iloc[-1]
        }
    
    @staticmethod
    def calculate_boll(
        prices: pd.Series,
        period: int = 20,
        std_dev: float = 2.0
    ) -> Dict[str, float]:
        """
        计算布林带
        
        Returns:
            dict: {
                "upper": 上轨,
                "middle": 中轨(MA),
                "lower": 下轨
            }
        """
        if len(prices) < period:
            return {"upper": None, "middle": None, "lower": None}
        
        middle = prices.rolling(window=period).mean()
        std = prices.rolling(window=period).std()
        
        upper = middle + std_dev * std
        lower = middle - std_dev * std
        
        return {
            "upper": upper.iloc[-1],
            "middle": middle.iloc[-1],
            "lower": lower.iloc[-1]
        }
    
    @staticmethod
    def calculate_volume_ratio(
        volumes: pd.Series,
        current_volume: float,
        period: int = 5
    ) -> Optional[float]:
        """
        计算量比
        
        量比 = 当日成交量 / 过去N日平均成交量
        """
        if len(volumes) < period:
            return None
        
        avg_volume = volumes.tail(period).mean()
        if avg_volume == 0:
            return None
        
        return current_volume / avg_volume
    
    @staticmethod
    def check_golden_cross(
        short_ma: pd.Series,
        long_ma: pd.Series,
        lookback: int = 3
    ) -> bool:
        """
        检测金叉信号
        
        金叉: 短期均线上穿长期均线
        """
        if len(short_ma) < lookback + 1 or len(long_ma) < lookback + 1:
            return False
        
        # 当前: 短线在长线上方
        # 之前: 短线在长线下方
        current_above = short_ma.iloc[-1] > long_ma.iloc[-1]
        prev_below = short_ma.iloc[-lookback-1] <= long_ma.iloc[-lookback-1]
        
        return current_above and prev_below
    
    @staticmethod
    def check_death_cross(
        short_ma: pd.Series,
        long_ma: pd.Series,
        lookback: int = 3
    ) -> bool:
        """
        检测死叉信号
        
        死叉: 短期均线下穿长期均线
        """
        if len(short_ma) < lookback + 1 or len(long_ma) < lookback + 1:
            return False
        
        current_below = short_ma.iloc[-1] < long_ma.iloc[-1]
        prev_above = short_ma.iloc[-lookback-1] >= long_ma.iloc[-lookback-1]
        
        return current_below and prev_above
    
    @staticmethod
    def check_bullish_alignment(mas: Dict[str, float]) -> bool:
        """
        检测多头排列
        
        多头排列: MA5 > MA10 > MA20 > MA60
        """
        ma5 = mas.get("ma5")
        ma10 = mas.get("ma10")
        ma20 = mas.get("ma20")
        ma60 = mas.get("ma60")
        
        if None in [ma5, ma10, ma20, ma60]:
            return False
        
        return ma5 > ma10 > ma20 > ma60
    
    @staticmethod
    def calculate_consecutive_inflow_days(money_flow_data: List[Dict]) -> int:
        """
        计算连续资金流入天数
        """
        if not money_flow_data:
            return 0
        
        consecutive_days = 0
        for data in reversed(money_flow_data):
            if data.get("main_net_inflow", 0) > 0:
                consecutive_days += 1
            else:
                break
        
        return consecutive_days


class StrategyEvaluator:
    """策略评估器 - 根据不同市场应用不同的过滤规则"""
    
    def __init__(self, market: str):
        self.market = market.upper()
        self.indicators = TechnicalIndicators()
    
    def evaluate_cn_stock(
        self,
        df: pd.DataFrame,
        quote: Dict,
        money_flow: Optional[Dict] = None
    ) -> Dict:
        """
        A股评估策略
        - 量能过滤: 量比 >= 2
        - 均线突破: 突破20/60日均线
        - 多头排列
        """
        close = df["close"]
        volume = df["volume"]
        
        # 计算指标
        mas = self.indicators.calculate_ma(close, [5, 10, 20, 60])
        macd = self.indicators.calculate_macd(close)
        rsi = self.indicators.calculate_rsi(close)
        volume_ratio = quote.get("volume_ratio", 1.0)
        
        # 评估信号
        signals = []
        score = 50  # 基础分
        
        # 量比检测 (核心指标)
        if volume_ratio >= 2.0:
            signals.append("放量突破")
            score += 15
        
        # 均线突破
        current_price = quote.get("current_price", close.iloc[-1])
        if mas.get("ma20") and current_price > mas["ma20"]:
            signals.append("站上20日线")
            score += 10
        if mas.get("ma60") and current_price > mas["ma60"]:
            signals.append("站上60日线")
            score += 10
        
        # 多头排列
        if self.indicators.check_bullish_alignment(mas):
            signals.append("多头排列")
            score += 10
        
        # MACD金叉
        if macd["histogram"] and macd["histogram"] > 0:
            signals.append("MACD金叉")
            score += 5
        
        # RSI超买/超卖
        if rsi:
            if 30 <= rsi <= 70:
                score += 5
            elif rsi > 80:
                signals.append("RSI超买")
                score -= 10
        
        # 资金流入
        if money_flow and money_flow.get("main_net_inflow", 0) > 0:
            signals.append("主力流入")
            score += 10
        
        return {
            "score": min(100, max(0, score)),
            "signals": signals,
            "indicators": {
                "ma": mas,
                "macd": macd,
                "rsi": rsi,
                "volume_ratio": volume_ratio
            }
        }
    
    def evaluate_hk_stock(
        self,
        df: pd.DataFrame,
        quote: Dict,
        fundamentals: Optional[Dict] = None
    ) -> Dict:
        """
        港股评估策略
        - 估值过滤: PB处于历史低位
        - 股息率 > 5%
        - 流动性过滤: 日均成交额 > 5000万
        """
        signals = []
        score = 50
        
        pb = quote.get("pb")
        dividend_yield = quote.get("dividend_yield", 0)
        volume = quote.get("volume", 0)
        price = quote.get("current_price", 0)
        
        # 估值检测
        if pb and pb < 1.0:
            signals.append("低估值")
            score += 15
        
        # 股息率
        if dividend_yield > 5:
            signals.append(f"高股息{dividend_yield:.1f}%")
            score += 15
        elif dividend_yield > 3:
            score += 5
        
        # 流动性
        daily_turnover = volume * price if volume and price else 0
        if daily_turnover < 50000000:  # 5000万港币
            signals.append("流动性风险")
            score -= 20
        
        # 技术面辅助
        close = df["close"]
        mas = self.indicators.calculate_ma(close, [20, 60])
        
        return {
            "score": min(100, max(0, score)),
            "signals": signals,
            "indicators": {
                "pb": pb,
                "dividend_yield": dividend_yield,
                "daily_turnover": daily_turnover,
                "ma": mas
            }
        }
    
    def evaluate_us_stock(
        self,
        df: pd.DataFrame,
        quote: Dict,
        fundamentals: Optional[Dict] = None
    ) -> Dict:
        """
        美股评估策略
        - 趋势过滤: 站稳50日均线
        - PEG < 1.5
        - 利润增长 > 20%
        """
        signals = []
        score = 50
        
        close = df["close"]
        mas = self.indicators.calculate_ma(close, [20, 50, 200])
        
        current_price = quote.get("current_price", close.iloc[-1])
        
        # 趋势检测 - 站稳50日均线
        if mas.get("ma50") and current_price > mas["ma50"]:
            signals.append("趋势向上")
            score += 10
        
        # 200日均线 (长期趋势)
        if mas.get("ma200") and current_price > mas["ma200"]:
            signals.append("长期趋势良好")
            score += 5
        
        # PEG估值
        if fundamentals:
            peg = fundamentals.get("peg")
            if peg and peg < 1.5:
                signals.append(f"PEG {peg:.2f}")
                score += 15
            elif peg and peg > 2.5:
                signals.append("估值偏高")
                score -= 10
            
            # 利润增长
            earnings_growth = fundamentals.get("earnings_growth", 0)
            if earnings_growth > 20:
                signals.append(f"高增长{earnings_growth:.0f}%")
                score += 15
        
        return {
            "score": min(100, max(0, score)),
            "signals": signals,
            "indicators": {
                "ma": mas,
                "peg": fundamentals.get("peg") if fundamentals else None,
                "earnings_growth": fundamentals.get("earnings_growth") if fundamentals else None
            }
        }
    
    def evaluate(
        self,
        df: pd.DataFrame,
        quote: Dict,
        money_flow: Optional[Dict] = None,
        fundamentals: Optional[Dict] = None
    ) -> Dict:
        """
        统一评估入口
        """
        if self.market == "CN":
            return self.evaluate_cn_stock(df, quote, money_flow)
        elif self.market == "HK":
            return self.evaluate_hk_stock(df, quote, fundamentals)
        else:  # US
            return self.evaluate_us_stock(df, quote, fundamentals)


def calculate_risk_control(
    current_price: float,
    market: str,
    entry_price: Optional[float] = None,
    highest_price: Optional[float] = None
) -> Dict:
    """
    计算风控参数
    
    Args:
        current_price: 当前价格
        market: 市场类型
        entry_price: 入场价格
        highest_price: 阶段最高价 (用于移动止盈)
    """
    from app.config import MarketConfig
    
    config = MarketConfig.get_market_config(market)
    stop_loss_pct = config["stop_loss"]
    
    base_price = entry_price or current_price
    
    result = {
        "stop_loss_price": round(base_price * (1 - stop_loss_pct), 2),
        "stop_loss_pct": stop_loss_pct * 100,
        "take_profit_price": round(base_price * 1.15, 2),  # 默认15%止盈
        "take_profit_pct": 15.0,
        "trailing_stop": False
    }
    
    # 美股启用移动止盈
    if market.upper() == "US" and highest_price:
        result["trailing_stop"] = True
        result["trailing_stop_price"] = round(highest_price * (1 - stop_loss_pct), 2)
        
        # 如果从高点回撤超过15%，触发止盈
        if current_price < highest_price * 0.85:
            result["trailing_stop_triggered"] = True
    
    return result
