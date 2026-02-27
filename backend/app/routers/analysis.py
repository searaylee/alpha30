"""
AI 分析 API 路由
"""
from fastapi import APIRouter, HTTPException, Depends

from app.models.schemas import AnalysisRequest

router = APIRouter()


@router.post("/")
async def analyze_stock(request: AnalysisRequest):
    """AI 分析股票"""
    # TODO: 实现具体逻辑，参考 main.py 中的实现
    raise HTTPException(status_code=501, detail="功能开发中")


@router.post("/batch")
async def batch_analyze(symbols: list[str]):
    """批量分析"""
    # TODO: 实现具体逻辑
    raise HTTPException(status_code=501, detail="功能开发中")
