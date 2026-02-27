"""
数据获取模块
============
支持多市场数据源：
- A股: AkShare (开源免费)
- 港股/美股: yfinance (Yahoo Finance)

数据类型:
- 实时/延时行情
- 历史K线数据
- 资金流向
- 基本面数据
"""
import asyncio
from datetime import datetime, timedelta
from typing import Optional, Dict, List, Any
from functools import lru_cache
import pandas as pd

# 延迟导入，避免启动时报错
try:
    import akshare as ak
except ImportError:
    ak = None

try:
    import yfinance as yf
except ImportError:
    yf = None


class DataFetcher:
    """统一数据获取接口"""
    
    def __init__(self):
        self._cache: Dict[str, Any] = {}
        self._cache_ttl = 300  # 缓存5分钟
    
    def _get_cache_key(self, market: str, symbol: str, data_type: str) -> str:
        return f"{market}:{symbol}:{data_type}"
    
    def _is_cache_valid(self, key: str) -> bool:
        if key not in self._cache:
            return False
        cached_time = self._cache[key].get("timestamp", 0)
        return (datetime.now().timestamp() - cached_time) < self._cache_ttl
    
    def _set_cache(self, key: str, data: Any):
        self._cache[key] = {
            "data": data,
            "timestamp": datetime.now().timestamp()
        }
    
    def _get_cache(self, key: str) -> Any:
        return self._cache.get(key, {}).get("data")


class CNStockFetcher(DataFetcher):
    """
    A股数据获取器
    使用 AkShare 获取数据
    """
    
    async def get_realtime_quote(self, symbol: str) -> Optional[Dict]:
        """
        获取A股实时行情
        
        Args:
            symbol: 股票代码，如 "300033"
        
        Returns:
            包含实时行情数据的字典
        """
        if ak is None:
            raise ImportError("请安装 akshare: pip install akshare")
        
        try:
            # 使用 akshare 获取实时行情
            # ak.stock_zh_a_spot_em() 获取全部A股实时数据
            df = await asyncio.to_thread(ak.stock_zh_a_spot_em)
            
            # 筛选指定股票
            stock_data = df[df["代码"] == symbol]
            
            if stock_data.empty:
                return None
            
            row = stock_data.iloc[0]
            return {
                "symbol": symbol,
                "name": row.get("名称", ""),
                "current_price": float(row.get("最新价", 0)),
                "change_pct": float(row.get("涨跌幅", 0)),
                "change_amount": float(row.get("涨跌额", 0)),
                "volume": float(row.get("成交量", 0)),
                "amount": float(row.get("成交额", 0)),
                "amplitude": float(row.get("振幅", 0)),
                "high": float(row.get("最高", 0)),
                "low": float(row.get("最低", 0)),
                "open": float(row.get("今开", 0)),
                "prev_close": float(row.get("昨收", 0)),
                "volume_ratio": float(row.get("量比", 1)),
                "turnover_rate": float(row.get("换手率", 0)),
                "pe": float(row.get("市盈率-动态", 0)) if row.get("市盈率-动态") else None,
                "pb": float(row.get("市净率", 0)) if row.get("市净率") else None,
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"获取A股实时数据失败: {e}")
            return None
    
    async def get_history_kline(
        self,
        symbol: str,
        period: str = "daily",
        start_date: Optional[str] = None,
        end_date: Optional[str] = None,
        adjust: str = "qfq"  # 前复权
    ) -> Optional[pd.DataFrame]:
        """
        获取A股历史K线数据
        
        Args:
            symbol: 股票代码
            period: 周期 (daily/weekly/monthly)
            start_date: 开始日期 YYYYMMDD
            end_date: 结束日期 YYYYMMDD
            adjust: 复权类型 (qfq/hfq/不复权)
        """
        if ak is None:
            raise ImportError("请安装 akshare: pip install akshare")
        
        try:
            if not start_date:
                start_date = (datetime.now() - timedelta(days=365)).strftime("%Y%m%d")
            if not end_date:
                end_date = datetime.now().strftime("%Y%m%d")
            
            df = await asyncio.to_thread(
                ak.stock_zh_a_hist,
                symbol=symbol,
                period=period,
                start_date=start_date,
                end_date=end_date,
                adjust=adjust
            )
            
            # 标准化列名
            df.columns = ["date", "open", "close", "high", "low", "volume", "amount", "amplitude", "change_pct", "change_amount", "turnover_rate"]
            df["date"] = pd.to_datetime(df["date"])
            df.set_index("date", inplace=True)
            
            return df
        except Exception as e:
            print(f"获取A股历史K线失败: {e}")
            return None
    
    async def get_money_flow(self, symbol: str) -> Optional[Dict]:
        """
        获取A股资金流向数据
        """
        if ak is None:
            raise ImportError("请安装 akshare: pip install akshare")
        
        try:
            # 个股资金流向
            df = await asyncio.to_thread(
                ak.stock_individual_fund_flow,
                stock=symbol,
                market="sh" if symbol.startswith("6") else "sz"
            )
            
            if df.empty:
                return None
            
            # 取最新一条数据
            latest = df.iloc[-1]
            return {
                "date": str(latest.get("日期", "")),
                "main_net_inflow": float(latest.get("主力净流入-净额", 0)),
                "main_net_inflow_pct": float(latest.get("主力净流入-净占比", 0)),
                "super_large_inflow": float(latest.get("超大单净流入-净额", 0)),
                "large_inflow": float(latest.get("大单净流入-净额", 0)),
                "medium_inflow": float(latest.get("中单净流入-净额", 0)),
                "small_inflow": float(latest.get("小单净流入-净额", 0)),
            }
        except Exception as e:
            print(f"获取资金流向失败: {e}")
            return None
    
    async def get_hot_sectors(self) -> List[Dict]:
        """
        获取A股热点板块
        """
        if ak is None:
            raise ImportError("请安装 akshare: pip install akshare")
        
        try:
            # 行业板块涨跌幅
            df = await asyncio.to_thread(ak.stock_board_industry_name_em)
            
            # 取涨幅前10的板块
            top_sectors = df.nlargest(10, "涨跌幅")
            
            return [
                {
                    "name": row["板块名称"],
                    "change_pct": float(row["涨跌幅"]),
                    "leader_stock": row.get("领涨股票", ""),
                    "leader_change": float(row.get("领涨股票-涨跌幅", 0))
                }
                for _, row in top_sectors.iterrows()
            ]
        except Exception as e:
            print(f"获取热点板块失败: {e}")
            return []


class HKUSStockFetcher(DataFetcher):
    """
    港股/美股数据获取器
    使用 yfinance 获取数据
    """
    
    def _format_symbol(self, symbol: str, market: str) -> str:
        """
        格式化股票代码为 yfinance 格式
        - 港股: 0700.HK
        - 美股: AAPL
        """
        if market == "HK":
            # 港股代码格式: 00700 -> 0700.HK
            code = symbol.replace(".HK", "").zfill(4)
            return f"{code}.HK"
        return symbol  # 美股直接返回
    
    async def get_realtime_quote(self, symbol: str, market: str = "US") -> Optional[Dict]:
        """
        获取港股/美股实时行情
        """
        if yf is None:
            raise ImportError("请安装 yfinance: pip install yfinance")
        
        try:
            formatted_symbol = self._format_symbol(symbol, market)
            ticker = yf.Ticker(formatted_symbol)
            info = await asyncio.to_thread(lambda: ticker.info)
            
            return {
                "symbol": symbol,
                "name": info.get("shortName", info.get("longName", "")),
                "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "change_pct": info.get("regularMarketChangePercent", 0) * 100 if info.get("regularMarketChangePercent") else 0,
                "prev_close": info.get("previousClose", 0),
                "open": info.get("open", info.get("regularMarketOpen", 0)),
                "high": info.get("dayHigh", info.get("regularMarketDayHigh", 0)),
                "low": info.get("dayLow", info.get("regularMarketDayLow", 0)),
                "volume": info.get("volume", info.get("regularMarketVolume", 0)),
                "market_cap": info.get("marketCap", 0),
                "pe": info.get("trailingPE"),
                "pb": info.get("priceToBook"),
                "dividend_yield": info.get("dividendYield", 0) * 100 if info.get("dividendYield") else 0,
                "52_week_high": info.get("fiftyTwoWeekHigh"),
                "52_week_low": info.get("fiftyTwoWeekLow"),
                "timestamp": datetime.now().isoformat()
            }
        except Exception as e:
            print(f"获取港股/美股实时数据失败: {e}")
            return None
    
    async def get_history_kline(
        self,
        symbol: str,
        market: str = "US",
        period: str = "1y",
        interval: str = "1d"
    ) -> Optional[pd.DataFrame]:
        """
        获取港股/美股历史K线
        
        Args:
            symbol: 股票代码
            market: 市场 (HK/US)
            period: 时间范围 (1d/5d/1mo/3mo/6mo/1y/2y/5y/10y/ytd/max)
            interval: K线周期 (1m/2m/5m/15m/30m/60m/90m/1h/1d/5d/1wk/1mo/3mo)
        """
        if yf is None:
            raise ImportError("请安装 yfinance: pip install yfinance")
        
        try:
            formatted_symbol = self._format_symbol(symbol, market)
            ticker = yf.Ticker(formatted_symbol)
            df = await asyncio.to_thread(
                ticker.history,
                period=period,
                interval=interval
            )
            
            if df.empty:
                return None
            
            # 标准化列名
            df.columns = [col.lower() for col in df.columns]
            return df
        except Exception as e:
            print(f"获取历史K线失败: {e}")
            return None
    
    async def get_fundamentals(self, symbol: str, market: str = "US") -> Optional[Dict]:
        """
        获取基本面数据
        """
        if yf is None:
            raise ImportError("请安装 yfinance: pip install yfinance")
        
        try:
            formatted_symbol = self._format_symbol(symbol, market)
            ticker = yf.Ticker(formatted_symbol)
            info = await asyncio.to_thread(lambda: ticker.info)
            
            return {
                "pe_trailing": info.get("trailingPE"),
                "pe_forward": info.get("forwardPE"),
                "peg": info.get("pegRatio"),
                "pb": info.get("priceToBook"),
                "ps": info.get("priceToSalesTrailing12Months"),
                "dividend_yield": info.get("dividendYield", 0) * 100 if info.get("dividendYield") else 0,
                "profit_margin": info.get("profitMargins", 0) * 100 if info.get("profitMargins") else 0,
                "roe": info.get("returnOnEquity", 0) * 100 if info.get("returnOnEquity") else 0,
                "revenue_growth": info.get("revenueGrowth", 0) * 100 if info.get("revenueGrowth") else 0,
                "earnings_growth": info.get("earningsGrowth", 0) * 100 if info.get("earningsGrowth") else 0,
                "debt_to_equity": info.get("debtToEquity"),
                "current_ratio": info.get("currentRatio"),
                "market_cap": info.get("marketCap"),
                "enterprise_value": info.get("enterpriseValue"),
            }
        except Exception as e:
            print(f"获取基本面数据失败: {e}")
            return None


# 工厂函数
def get_data_fetcher(market: str) -> DataFetcher:
    """
    根据市场类型返回对应的数据获取器
    """
    if market.upper() == "CN":
        return CNStockFetcher()
    else:
        return HKUSStockFetcher()


# 示例用法
if __name__ == "__main__":
    async def test():
        # 测试A股
        cn_fetcher = CNStockFetcher()
        quote = await cn_fetcher.get_realtime_quote("300033")
        print("A股实时行情:", quote)
        
        # 测试美股
        us_fetcher = HKUSStockFetcher()
        quote = await us_fetcher.get_realtime_quote("AAPL", "US")
        print("美股实时行情:", quote)
    
    asyncio.run(test())
