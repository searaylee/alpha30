"""
股票数据 API 路由
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional

from app.models.schemas import MarketType, StockCard

router = APIRouter()


@router.get("/{symbol}")
async def get_stock_detail(
    symbol: str,
    market: MarketType = Query(default=MarketType.CN)
):
    """获取个股详情"""
    # TODO: 实现具体逻辑
    raise HTTPException(status_code=501, detail="功能开发中")


@router.get("/{symbol}/kline")
async def get_stock_kline(
    symbol: str,
    market: MarketType = Query(default=MarketType.CN),
    period: str = Query(default="daily", description="日线/周线/月线")
):
    """获取K线数据"""
    # TODO: 实现具体逻辑
    raise HTTPException(status_code=501, detail="功能开发中")


@router.get("/{symbol}/money-flow")
async def get_money_flow(
    symbol: str,
    market: MarketType = Query(default=MarketType.CN)
):
    """获取资金流向"""
    # TODO: 实现具体逻辑
    raise HTTPException(status_code=501, detail="功能开发中")
