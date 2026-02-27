"""
Pydantic 数据模型定义
用于 API 请求/响应的数据验证和序列化
"""
from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import datetime
from enum import Enum


class MarketType(str, Enum):
    """市场类型"""
    CN = "CN"  # A股
    HK = "HK"  # 港股
    US = "US"  # 美股


class AnalysisFocus(str, Enum):
    """分析偏好"""
    TECHNICAL = "technical"   # 技术面
    FUNDAMENTAL = "fundamental"  # 基本面
    MACRO = "macro"  # 宏观


class OperationAdvice(str, Enum):
    """操作建议"""
    STRONG_BUY = "strong_buy"     # 强烈买入
    BUY = "buy"                    # 买入
    HOLD = "hold"                  # 观望
    SELL = "sell"                  # 卖出
    STRONG_SELL = "strong_sell"   # 清仓


# ============== 请求模型 ==============

class StockQuery(BaseModel):
    """股票查询请求"""
    symbol: str = Field(..., description="股票代码, 如: 300033, 00700.HK, AAPL")
    market: MarketType = Field(default=MarketType.CN, description="市场类型")


class AnalysisRequest(BaseModel):
    """AI分析请求"""
    symbol: str
    market: MarketType = MarketType.CN
    focus: AnalysisFocus = Field(default=AnalysisFocus.TECHNICAL, description="分析侧重点")
    gemini_api_key: Optional[str] = Field(default=None, description="用户自定义Gemini API Key")


class ConfigUpdateRequest(BaseModel):
    """配置更新请求"""
    gemini_api_key: Optional[str] = None
    analysis_focus: Optional[AnalysisFocus] = None


# ============== 响应模型 ==============

class MarketOverview(BaseModel):
    """市场概览"""
    market: MarketType
    market_name: str
    sentiment: str = Field(..., description="市场情绪: 偏多/偏空/震荡")
    activity_index: float = Field(..., description="游资活跃度 0-100")
    emotion_index: int = Field(..., description="情绪指数 0-100")
    scanned_stocks: int = Field(..., description="扫描股票数")
    signal_count: int = Field(..., description="生成信号数")
    strong_buy_count: int = Field(..., description="强烈买入数")
    buy_count: int = Field(..., description="建议买入数")


class HotSector(BaseModel):
    """热点板块"""
    name: str
    change_pct: float = Field(..., description="涨跌幅百分比")


class TechnicalIndicators(BaseModel):
    """技术指标"""
    ma5: Optional[float] = None
    ma10: Optional[float] = None
    ma20: Optional[float] = None
    ma60: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_hist: Optional[float] = None
    rsi: Optional[float] = None
    volume_ratio: Optional[float] = Field(default=None, description="量比")
    consecutive_inflow_days: Optional[int] = Field(default=None, description="连续流入天数")


class FundamentalIndicators(BaseModel):
    """基本面指标"""
    pe: Optional[float] = Field(default=None, description="市盈率")
    pb: Optional[float] = Field(default=None, description="市净率")
    peg: Optional[float] = Field(default=None, description="PEG估值")
    dividend_yield: Optional[float] = Field(default=None, description="股息率%")
    profit_growth: Optional[float] = Field(default=None, description="利润增长率%")
    roe: Optional[float] = Field(default=None, description="净资产收益率%")


class RiskControl(BaseModel):
    """风控参数"""
    stop_loss_price: float = Field(..., description="止损价")
    stop_loss_pct: float = Field(..., description="止损百分比")
    take_profit_price: Optional[float] = Field(default=None, description="止盈价")
    take_profit_pct: Optional[float] = Field(default=None, description="止盈百分比")
    trailing_stop: bool = Field(default=False, description="是否启用移动止盈")


class AIAnalysis(BaseModel):
    """AI分析结果"""
    core_logic: str = Field(..., description="核心逻辑推演 (100字左右)")
    confidence: float = Field(..., description="置信度 0-100")
    focus_type: AnalysisFocus
    generated_at: datetime = Field(default_factory=datetime.now)


class StockCard(BaseModel):
    """个股核心卡片"""
    symbol: str = Field(..., description="股票代码")
    name: str = Field(..., description="股票名称")
    market: MarketType
    
    # AI 评分
    ai_score: int = Field(..., ge=0, le=100, description="AI综合评分")
    
    # 标签系统
    tags: List[str] = Field(default=[], description="标签列表")
    
    # 价格信息
    current_price: float = Field(..., description="当前价格")
    change_pct: float = Field(..., description="涨跌幅%")
    change_20d_pct: Optional[float] = Field(default=None, description="20日涨幅%")
    
    # 风控
    risk_control: RiskControl
    
    # 操作建议
    advice: OperationAdvice
    advice_text: str = Field(..., description="操作建议文字")
    
    # 建议周期
    hold_period: str = Field(default="短线", description="建议周期")
    expected_return: float = Field(default=0, description="预期收益%")
    stop_loss_space: float = Field(default=0, description="止损空间%")
    risk_reward_ratio: str = Field(default="3.0:1", description="盈亏比")
    
    # 技术指标
    technical: TechnicalIndicators
    
    # 基本面指标
    fundamental: FundamentalIndicators
    
    # AI分析
    ai_analysis: Optional[AIAnalysis] = None
    
    # 更新时间
    updated_at: datetime = Field(default_factory=datetime.now)


class StockListResponse(BaseModel):
    """股票列表响应"""
    market_overview: MarketOverview
    hot_sectors: List[HotSector]
    stocks: List[StockCard]
    total_count: int
    page: int = 1
    page_size: int = 20
