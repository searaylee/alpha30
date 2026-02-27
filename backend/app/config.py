"""
应用配置管理模块
支持环境变量和动态配置
"""
from pydantic_settings import BaseSettings
from typing import Optional
from functools import lru_cache


class Settings(BaseSettings):
    """应用配置"""
    # 应用基础配置
    app_name: str = "Alpha30 智能选股系统"
    debug: bool = True
    api_prefix: str = "/api/v1"
    
    # CORS 配置
    cors_origins: list = ["http://localhost:5173", "http://localhost:3000"]
    
    # Gemini API 配置 (用户可通过前端配置)
    gemini_api_key: Optional[str] = None
    gemini_model: str = "gemini-1.5-flash"
    
    # 市场配置
    default_market: str = "CN"  # CN: A股, HK: 港股, US: 美股
    
    # 风控参数 (硬编码默认值)
    stop_loss_cn: float = 0.08   # A股止损 8%
    stop_loss_hk: float = 0.10   # 港股止损 10%
    stop_loss_us: float = 0.15   # 美股移动止盈回撤 15%
    
    # 数据缓存配置
    cache_ttl: int = 300  # 缓存过期时间(秒)
    
    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


class MarketConfig:
    """市场特定配置 - 针对30%收益目标的跨市场策略"""
    
    MARKETS = {
        "CN": {
            "name": "A股",
            "currency": "CNY",
            "stop_loss": 0.08,
            "focus_tags": ["政策共振", "机构资金流入", "量价齐升", "放量突破", "双金叉"],
            "analysis_focus": "技术面",
            "filters": {
                "volume_ratio_min": 2.0,      # 量比 >= 2
                "ma_breakout": [20, 60],       # 突破20/60日均线
                "trend": "bullish_alignment"   # 多头排列
            }
        },
        "HK": {
            "name": "港股",
            "currency": "HKD",
            "stop_loss": 0.10,
            "focus_tags": ["股息率", "南向资金净流入", "AH股溢价收敛", "低估值"],
            "analysis_focus": "基本面",
            "filters": {
                "pb_percentile_max": 20,       # PB处于历史20%分位以下
                "dividend_yield_min": 5.0,     # 股息率 > 5%
                "daily_turnover_min": 50000000 # 日均成交额 > 5000万港币
            }
        },
        "US": {
            "name": "美股",
            "currency": "USD",
            "stop_loss": 0.15,  # 移动止盈
            "focus_tags": ["盈利超预期", "产业趋势", "PEG估值", "AI", "半导体"],
            "analysis_focus": "宏观",
            "filters": {
                "ma_support": 50,              # 站稳50日均线
                "profit_growth_min": 20,       # 前瞻利润增长 > 20%
                "peg_max": 1.5,                # PEG < 1.5
                "index_trend": "nasdaq100_up"  # 纳斯达克100上升趋势
            }
        }
    }
    
    @classmethod
    def get_market_config(cls, market: str) -> dict:
        return cls.MARKETS.get(market.upper(), cls.MARKETS["CN"])


@lru_cache()
def get_settings() -> Settings:
    return Settings()
