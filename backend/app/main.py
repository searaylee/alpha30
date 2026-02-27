"""
Alpha30 智能选股分析系统 - FastAPI 后端主入口
================================================
功能：
- 提供 RESTful API 接口
- 集成 AkShare/yfinance 获取股票数据
- 计算技术指标 (MA, MACD, RSI, PEG等)
- 调用 Gemini API 进行智能分析
- 支持 A股/港股/美股 跨市场策略
"""
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime
from typing import Optional, Dict, Any

from fastapi import FastAPI, HTTPException, Query, Depends, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.config import get_settings, Settings, MarketConfig
from app.models.schemas import (
    MarketType, AnalysisFocus, OperationAdvice,
    StockQuery, AnalysisRequest, ConfigUpdateRequest,
    MarketOverview, HotSector, StockCard, StockListResponse,
    TechnicalIndicators, FundamentalIndicators, RiskControl, AIAnalysis
)
from app.routers import stocks, analysis, market


# ============== 数据源状态 ==============

class DataSourceStatus:
    """数据源状态管理"""
    def __init__(self):
        self.akshare_available = False
        self.yfinance_available = False
        self.last_check = None
        self.errors = {}
    
    async def check_all(self):
        """检测所有数据源可用性"""
        self.last_check = datetime.now()
        self.errors = {}
        
        # 检测 AkShare
        try:
            import akshare as ak
            # 尝试简单调用
            self.akshare_available = True
        except ImportError:
            self.akshare_available = False
            self.errors["akshare"] = "未安装 akshare，请运行: pip install akshare"
        except Exception as e:
            self.akshare_available = False
            self.errors["akshare"] = str(e)
        
        # 检测 yfinance
        try:
            import yfinance as yf
            self.yfinance_available = True
        except ImportError:
            self.yfinance_available = False
            self.errors["yfinance"] = "未安装 yfinance，请运行: pip install yfinance"
        except Exception as e:
            self.yfinance_available = False
            self.errors["yfinance"] = str(e)
        
        return self.to_dict()
    
    def to_dict(self):
        return {
            "akshare": {
                "available": self.akshare_available,
                "description": "A股数据源 (实时行情、历史K线、资金流向)",
                "error": self.errors.get("akshare")
            },
            "yfinance": {
                "available": self.yfinance_available,
                "description": "港股/美股数据源 (Yahoo Finance)",
                "error": self.errors.get("yfinance")
            },
            "last_check": self.last_check.isoformat() if self.last_check else None
        }


data_source_status = DataSourceStatus()


# ============== 应用生命周期管理 ==============

@asynccontextmanager
async def lifespan(app: FastAPI):
    """应用启动和关闭时的钩子"""
    print("=" * 50)
    print("Alpha30 智能选股系统启动中...")
    print(f"启动时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 50)
    
    # 初始化
    app.state.cache = {}
    app.state.user_config = {
        "gemini_api_key": None,
        "analysis_focus": AnalysisFocus.TECHNICAL
    }
    
    # 数据源检测延迟到首次调用时进行
    print("数据源将在首次调用时检测...")
    
    yield
    
    print("Alpha30 系统关闭...")


# ============== 创建 FastAPI 应用 ==============

def create_app() -> FastAPI:
    settings = get_settings()
    
    app = FastAPI(
        title=settings.app_name,
        description="""
## Alpha30 智能选股分析系统 API

### 核心功能
- **市场数据**: 获取 A股/港股/美股 实时行情和热点板块
- **智能选股**: AI 驱动的选股策略，针对 30% 年化收益目标
- **风控管理**: 自动计算止损/止盈价位
- **大模型分析**: 集成 Gemini API 生成核心逻辑推演
- **数据源调试**: 支持检测和测试数据源连接

### 跨市场策略
- **A股**: 动量突破 + 政策共振 (进攻型)
- **港股**: 低估值均值回归 + 高股息 (防御型)
- **美股**: 科技趋势跟随 + PEG估值 (成长型)
        """,
        version="1.0.0",
        lifespan=lifespan,
        docs_url="/docs",
        redoc_url="/redoc"
    )
    
    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )
    
    return app


app = create_app()


# ============== 依赖注入 ==============

async def get_user_config():
    return app.state.user_config


# ============== 根路由和健康检查 ==============

@app.get("/", tags=["系统"])
async def root():
    return {
        "name": "Alpha30 智能选股系统",
        "version": "1.0.0",
        "status": "running",
        "docs": "/docs",
        "timestamp": datetime.now().isoformat()
    }


@app.get("/health", tags=["系统"])
async def health_check():
    return {"status": "healthy", "timestamp": datetime.now().isoformat()}


# ============== 数据源管理 API ==============

@app.get("/api/v1/datasource/status", tags=["数据源"])
async def get_datasource_status():
    """获取数据源状态"""
    return data_source_status.to_dict()


@app.post("/api/v1/datasource/check", tags=["数据源"])
async def check_datasource():
    """重新检测数据源可用性"""
    return await data_source_status.check_all()


class TestStockRequest(BaseModel):
    symbol: str
    market: MarketType = MarketType.CN


@app.post("/api/v1/datasource/test", tags=["数据源"])
async def test_datasource(request: TestStockRequest):
    """
    测试数据源 - 获取指定股票的实时数据
    用于调试数据源连接是否正常
    """
    symbol = request.symbol
    market = request.market.value
    
    result = {
        "symbol": symbol,
        "market": market,
        "success": False,
        "data": None,
        "error": None,
        "timestamp": datetime.now().isoformat()
    }
    
    try:
        if market == "CN":
            # A股使用 AkShare
            if not data_source_status.akshare_available:
                result["error"] = "AkShare 不可用，请先安装: pip install akshare"
                return result
            
            import akshare as ak
            # 获取实时行情
            df = ak.stock_zh_a_spot_em()
            stock_data = df[df["代码"] == symbol]
            
            if stock_data.empty:
                result["error"] = f"未找到股票: {symbol}"
                return result
            
            row = stock_data.iloc[0]
            result["success"] = True
            result["data"] = {
                "name": row.get("名称", ""),
                "current_price": float(row.get("最新价", 0)),
                "change_pct": float(row.get("涨跌幅", 0)),
                "volume": float(row.get("成交量", 0)),
                "amount": float(row.get("成交额", 0)),
                "high": float(row.get("最高", 0)),
                "low": float(row.get("最低", 0)),
                "open": float(row.get("今开", 0)),
                "prev_close": float(row.get("昨收", 0)),
                "volume_ratio": float(row.get("量比", 1)),
                "turnover_rate": float(row.get("换手率", 0)),
                "pe": float(row.get("市盈率-动态", 0)) if row.get("市盈率-动态") else None,
                "pb": float(row.get("市净率", 0)) if row.get("市净率") else None,
            }
        else:
            # 港股/美股使用 yfinance
            if not data_source_status.yfinance_available:
                result["error"] = "yfinance 不可用，请先安装: pip install yfinance"
                return result
            
            import yfinance as yf
            
            # 格式化股票代码
            if market == "HK":
                formatted_symbol = f"{symbol.zfill(4)}.HK"
            else:
                formatted_symbol = symbol
            
            ticker = yf.Ticker(formatted_symbol)
            info = ticker.info
            
            if not info or info.get("regularMarketPrice") is None:
                result["error"] = f"未找到股票: {formatted_symbol}"
                return result
            
            result["success"] = True
            result["data"] = {
                "name": info.get("shortName", info.get("longName", "")),
                "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "change_pct": (info.get("regularMarketChangePercent", 0) or 0) * 100,
                "prev_close": info.get("previousClose", 0),
                "open": info.get("open", info.get("regularMarketOpen", 0)),
                "high": info.get("dayHigh", info.get("regularMarketDayHigh", 0)),
                "low": info.get("dayLow", info.get("regularMarketDayLow", 0)),
                "volume": info.get("volume", info.get("regularMarketVolume", 0)),
                "market_cap": info.get("marketCap", 0),
                "pe": info.get("trailingPE"),
                "pb": info.get("priceToBook"),
                "dividend_yield": (info.get("dividendYield", 0) or 0) * 100,
            }
    
    except Exception as e:
        result["error"] = str(e)
    
    return result


# ============== 配置中心 API ==============

def mask_api_key(key: str) -> str:
    """对 API Key 进行掩码处理，只显示前4位和后3位"""
    if not key or len(key) < 10:
        return "••••••••"
    return key[:4] + "••••••••••" + key[-3:]


@app.get("/api/v1/config", tags=["配置中心"])
async def get_config(user_config: dict = Depends(get_user_config)):
    """获取当前配置"""
    api_key = user_config.get("gemini_api_key")
    return {
        "gemini_configured": api_key is not None,
        "gemini_key_masked": mask_api_key(api_key) if api_key else None,
        "analysis_focus": user_config.get("analysis_focus", AnalysisFocus.TECHNICAL),
        "markets": list(MarketConfig.MARKETS.keys()),
        "market_configs": {
            k: {
                "name": v["name"],
                "focus_tags": v["focus_tags"],
                "stop_loss": v["stop_loss"]
            } for k, v in MarketConfig.MARKETS.items()
        },
        "datasource": data_source_status.to_dict()
    }


@app.post("/api/v1/config", tags=["配置中心"])
async def update_config(
    config: ConfigUpdateRequest,
    user_config: dict = Depends(get_user_config)
):
    """更新用户配置"""
    if config.gemini_api_key is not None:
        user_config["gemini_api_key"] = config.gemini_api_key
    if config.analysis_focus is not None:
        user_config["analysis_focus"] = config.analysis_focus
    
    api_key = user_config.get("gemini_api_key")
    return {
        "message": "配置更新成功",
        "gemini_configured": api_key is not None,
        "gemini_key_masked": mask_api_key(api_key) if api_key else None,
        "analysis_focus": user_config.get("analysis_focus")
    }


# ============== Gemini 连接测试 API ==============

@app.post("/api/v1/gemini/test", tags=["配置中心"])
async def test_gemini_connection(user_config: dict = Depends(get_user_config)):
    """
    测试 Gemini API 连接是否正常
    通过发送一个简单的请求来验证 API Key 的有效性
    """
    api_key = user_config.get("gemini_api_key")
    
    if not api_key:
        return {
            "status": "not_configured",
            "message": "未配置 API Key"
        }
    
    try:
        import google.generativeai as genai
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel("gemini-2.0-flash")
        response = model.generate_content("Hello, respond with just 'OK'.")
        
        if response and response.text:
            return {
                "status": "connected",
                "message": "连接成功，API Key 有效"
            }
        else:
            return {
                "status": "error",
                "message": "API 响应异常，请检查 Key 是否有效"
            }
    except Exception as e:
        error_msg = str(e)
        if "API_KEY_INVALID" in error_msg or "invalid" in error_msg.lower():
            return {
                "status": "invalid",
                "message": "API Key 无效，请检查后重新输入"
            }
        return {
            "status": "error",
            "message": f"连接失败: {error_msg}"
        }


# ============== 市场概览 API ==============

@app.get("/api/v1/market/overview", response_model=MarketOverview, tags=["市场数据"])
async def get_market_overview(market: MarketType = Query(default=MarketType.CN)):
    """获取市场概览数据"""
    market_config = MarketConfig.get_market_config(market.value)
    
    return MarketOverview(
        market=market,
        market_name=market_config["name"],
        sentiment="偏多",
        activity_index=76.0,
        emotion_index=83,
        scanned_stocks=279,
        signal_count=9,
        strong_buy_count=9,
        buy_count=0
    )


@app.get("/api/v1/market/hot-sectors", response_model=list[HotSector], tags=["市场数据"])
async def get_hot_sectors(market: MarketType = Query(default=MarketType.CN)):
    """获取热点板块数据"""
    # 尝试从真实数据源获取
    if market == MarketType.CN and data_source_status.akshare_available:
        try:
            import akshare as ak
            df = ak.stock_board_industry_name_em()
            top_sectors = df.nlargest(6, "涨跌幅")
            return [
                HotSector(
                    name=row["板块名称"],
                    change_pct=float(row["涨跌幅"])
                )
                for _, row in top_sectors.iterrows()
            ]
        except Exception as e:
            print(f"获取热点板块失败: {e}")
    
    # 返回模拟数据
    return [
        HotSector(name="人工智能科技", change_pct=3.39),
        HotSector(name="算力", change_pct=3.88),
        HotSector(name="银行", change_pct=1.67),
        HotSector(name="半导体", change_pct=4.77),
    ]


# ============== 股票数据 API ==============

@app.get("/api/v1/stocks", response_model=StockListResponse, tags=["股票数据"])
async def get_stock_list(
    market: MarketType = Query(default=MarketType.CN),
    min_score: int = Query(default=80, ge=0, le=100),
    advice_filter: Optional[OperationAdvice] = Query(default=None),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100)
):
    """获取股票推荐列表"""
    market_overview = await get_market_overview(market)
    hot_sectors = await get_hot_sectors(market)
    market_config = MarketConfig.get_market_config(market.value)
    
    sample_stock = StockCard(
        symbol="300033",
        name="同花顺",
        market=market,
        ai_score=98,
        tags=["放量突破", "双金叉", "大单流入", "游资"],
        current_price=470.86,
        change_pct=3.5,
        change_20d_pct=1.69,
        risk_control=RiskControl(
            stop_loss_price=round(470.86 * (1 - market_config["stop_loss"]), 2),
            stop_loss_pct=market_config["stop_loss"] * 100,
            take_profit_price=round(470.86 * 1.15, 2),
            take_profit_pct=15.0,
            trailing_stop=(market.value == "US")
        ),
        advice=OperationAdvice.STRONG_BUY,
        advice_text="强势突破，建议现价或小回调幅度时介入",
        hold_period="短线 1-2周",
        expected_return=15.0,
        stop_loss_space=5.0,
        risk_reward_ratio="3.0:1",
        technical=TechnicalIndicators(
            ma5=465.0,
            ma20=450.0,
            ma60=420.0,
            volume_ratio=2.01,
            consecutive_inflow_days=6
        ),
        fundamental=FundamentalIndicators(
            pe=45.5,
            pb=8.2,
            peg=1.2,
            profit_growth=38.0
        ),
        ai_analysis=AIAnalysis(
            core_logic="【放量突破+价格突破+双金叉+大单净流入】同花顺量突破关键阻力位，量能较前期放大5.0倍，资金抢筹明显。",
            confidence=95.0,
            focus_type=AnalysisFocus.TECHNICAL
        )
    )
    
    return StockListResponse(
        market_overview=market_overview,
        hot_sectors=hot_sectors,
        stocks=[sample_stock],
        total_count=1,
        page=page,
        page_size=page_size
    )


# ============== 单股分析 API ==============

@app.get("/api/v1/stocks/{symbol}", tags=["股票数据"])
async def get_stock_detail(
    symbol: str,
    market: MarketType = Query(default=MarketType.CN)
):
    """
    获取单只股票详情 - 实时数据
    支持 A股/港股/美股
    """
    market_config = MarketConfig.get_market_config(market.value)
    
    # 获取实时数据
    test_request = TestStockRequest(symbol=symbol, market=market)
    test_result = await test_datasource(test_request)
    
    if not test_result["success"]:
        raise HTTPException(
            status_code=400,
            detail=test_result["error"] or f"无法获取股票 {symbol} 的数据"
        )
    
    data = test_result["data"]
    current_price = data["current_price"]
    
    # 构建股票卡片
    stock = StockCard(
        symbol=symbol,
        name=data.get("name", symbol),
        market=market,
        ai_score=75,  # 默认评分，需要AI分析后更新
        tags=market_config["focus_tags"][:3],
        current_price=current_price,
        change_pct=data.get("change_pct", 0),
        change_20d_pct=None,
        risk_control=RiskControl(
            stop_loss_price=round(current_price * (1 - market_config["stop_loss"]), 2),
            stop_loss_pct=market_config["stop_loss"] * 100,
            take_profit_price=round(current_price * 1.15, 2),
            take_profit_pct=15.0,
            trailing_stop=(market.value == "US")
        ),
        advice=OperationAdvice.HOLD,
        advice_text="请使用AI分析获取详细建议",
        hold_period="待分析",
        expected_return=15.0,
        stop_loss_space=market_config["stop_loss"] * 100,
        risk_reward_ratio="3.0:1",
        technical=TechnicalIndicators(
            volume_ratio=data.get("volume_ratio"),
        ),
        fundamental=FundamentalIndicators(
            pe=data.get("pe"),
            pb=data.get("pb"),
            dividend_yield=data.get("dividend_yield"),
        ),
        ai_analysis=None
    )
    
    return {
        "stock": stock,
        "raw_data": data,
        "data_source": "akshare" if market == MarketType.CN else "yfinance",
        "timestamp": datetime.now().isoformat()
    }


@app.post("/api/v1/stocks/{symbol}/analyze", tags=["AI分析"])
async def analyze_single_stock(
    symbol: str,
    market: MarketType = Query(default=MarketType.CN),
    focus: AnalysisFocus = Query(default=AnalysisFocus.TECHNICAL),
    user_config: dict = Depends(get_user_config)
):
    """
    对单只股票进行AI分析
    1. 获取实时数据
    2. 计算技术指标
    3. 调用Gemini生成分析
    """
    # 获取股票数据
    stock_result = await get_stock_detail(symbol, market)
    stock_data = stock_result["raw_data"]
    
    api_key = user_config.get("gemini_api_key")
    
    # 构建分析结果
    analysis_result = {
        "symbol": symbol,
        "name": stock_data.get("name", symbol),
        "market": market.value,
        "current_price": stock_data.get("current_price"),
        "change_pct": stock_data.get("change_pct"),
        "focus": focus.value,
        "gemini_enabled": api_key is not None,
        "analysis": None,
        "timestamp": datetime.now().isoformat()
    }
    
    if api_key:
        # 有 API Key，尝试调用 Gemini
        try:
            from app.services.gemini_client import GeminiClient, AnalysisFocus as GeminiFocus
            
            client = GeminiClient(api_key)
            
            # 准备指标数据
            indicators = {
                "ma": {},
                "volume_ratio": stock_data.get("volume_ratio"),
                "signals": []
            }
            
            result = await client.analyze_stock(
                stock_data,
                indicators,
                market.value,
                GeminiFocus(focus.value)
            )
            
            analysis_result["analysis"] = result
            
        except Exception as e:
            analysis_result["analysis"] = {
                "error": str(e),
                "core_logic": f"AI分析失败: {str(e)}",
                "confidence": 0
            }
    else:
        # 无 API Key，返回基础分析
        market_config = MarketConfig.get_market_config(market.value)
        change_pct = stock_data.get("change_pct", 0)
        
        if change_pct > 3:
            advice = "当前涨幅较大，建议等待回调后介入"
            confidence = 60
        elif change_pct > 0:
            advice = "股价温和上涨，可关注量能变化"
            confidence = 70
        elif change_pct > -3:
            advice = "股价小幅调整，注意支撑位表现"
            confidence = 65
        else:
            advice = "跌幅较大，建议观望等待企稳信号"
            confidence = 50
        
        analysis_result["analysis"] = {
            "core_logic": advice,
            "confidence": confidence,
            "tags": market_config["focus_tags"][:3],
            "note": "未配置 Gemini API Key，显示基础分析。配置后可获得AI深度分析。"
        }
    
    return analysis_result


# ============== AI 分析 API ==============

@app.post("/api/v1/analysis", tags=["AI分析"])
async def analyze_stock(
    request: AnalysisRequest,
    user_config: dict = Depends(get_user_config)
):
    """调用 Gemini API 进行智能分析"""
    api_key = request.gemini_api_key or user_config.get("gemini_api_key")
    
    if not api_key:
        raise HTTPException(
            status_code=400,
            detail="请先在配置中心设置 Gemini API Key"
        )
    
    # 调用单股分析
    return await analyze_single_stock(
        request.symbol,
        request.market,
        request.focus,
        {"gemini_api_key": api_key}
    )


# ============== 异常处理 ==============

@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content={
            "error": "服务器内部错误",
            "detail": str(exc) if get_settings().debug else "请联系管理员",
            "timestamp": datetime.now().isoformat()
        }
    )


# ============== 启动入口 ==============

if __name__ == "__main__":
    import uvicorn
    
    settings = get_settings()
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level="info"
    )
