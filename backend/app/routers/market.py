"""
市场数据 API 路由
"""
from fastapi import APIRouter, Query

from app.models.schemas import MarketType

router = APIRouter()


@router.get("/sentiment")
async def get_market_sentiment(market: MarketType = Query(default=MarketType.CN)):
    """获取市场情绪指数"""
    # TODO: 实现具体逻辑
    return {"sentiment": "偏多", "index": 83}


@router.get("/sectors")
async def get_sector_performance(market: MarketType = Query(default=MarketType.CN)):
    """获取板块表现"""
    # TODO: 实现具体逻辑
    return []
