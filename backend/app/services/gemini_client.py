"""
Gemini API 集成模块
===================
封装对 Google Gemini API 的调用，用于生成智能分析报告

功能：
- 格式化 Prompt 构建
- 结构化 JSON 输出解析
- 针对不同市场的分析策略
"""
import json
import asyncio
from typing import Dict, Optional, List
from datetime import datetime
from enum import Enum

try:
    import google.generativeai as genai
except ImportError:
    genai = None


class AnalysisFocus(str, Enum):
    """分析侧重点"""
    TECHNICAL = "technical"      # 技术面
    FUNDAMENTAL = "fundamental"  # 基本面
    MACRO = "macro"             # 宏观


class GeminiClient:
    """Gemini API 客户端"""
    
    def __init__(self, api_key: str, model: str = "gemini-1.5-flash"):
        if genai is None:
            raise ImportError("请安装 google-generativeai: pip install google-generativeai")
        
        self.api_key = api_key
        self.model_name = model
        
        # 配置 API
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel(model)
    
    def _build_system_prompt(self, market: str, focus: AnalysisFocus) -> str:
        """
        构建系统提示词
        根据市场和分析侧重点定制
        """
        market_prompts = {
            "CN": """你是一位专业的A股分析师，专注于动量交易和政策分析。
分析重点：
- 量价关系：关注放量突破、量比异动
- 资金流向：主力资金、北向资金动向
- 政策催化：关注政策利好板块
- 技术形态：均线多头排列、MACD金叉、突破形态
评估标签倾向：政策共振、机构资金流入、量价齐升、放量突破、双金叉""",
            
            "HK": """你是一位专业的港股分析师，专注于价值投资和股息策略。
分析重点：
- 估值水平：PB分位、股息率
- 资金动向：南向资金净流入
- AH股溢价：溢价收敛机会
- 基本面质量：盈利稳定性、派息记录
评估标签倾向：股息率、南向资金净流入、AH股溢价收敛、低估值""",
            
            "US": """你是一位专业的美股分析师，专注于成长股和科技趋势。
分析重点：
- 成长性：营收增长、盈利增长
- 估值合理性：PEG、PS估值
- 产业趋势：AI、半导体、云计算等
- 技术趋势：50日/200日均线支撑
评估标签倾向：盈利超预期、产业趋势、PEG估值、AI、半导体"""
        }
        
        focus_prompts = {
            AnalysisFocus.TECHNICAL: "请侧重技术面分析，关注量价关系、趋势形态、技术指标信号。",
            AnalysisFocus.FUNDAMENTAL: "请侧重基本面分析，关注估值水平、盈利能力、财务健康度。",
            AnalysisFocus.MACRO: "请侧重宏观分析，关注行业景气度、政策环境、市场情绪。"
        }
        
        return f"""{market_prompts.get(market, market_prompts["CN"])}

{focus_prompts.get(focus, focus_prompts[AnalysisFocus.TECHNICAL])}

你的分析需要：
1. 简洁明了，控制在100字左右
2. 直接给出核心逻辑和判断
3. 使用专业但易懂的表述
4. 明确指出关键信号和风险点"""
    
    def _build_analysis_prompt(
        self,
        stock_info: Dict,
        indicators: Dict,
        market: str
    ) -> str:
        """
        构建分析请求的 Prompt
        """
        prompt = f"""请分析以下股票并给出投资建议：

## 基本信息
- 股票代码: {stock_info.get('symbol', 'N/A')}
- 股票名称: {stock_info.get('name', 'N/A')}
- 当前价格: {stock_info.get('current_price', 'N/A')}
- 涨跌幅: {stock_info.get('change_pct', 0):.2f}%

## 技术指标
- MA5: {indicators.get('ma', {}).get('ma5', 'N/A')}
- MA20: {indicators.get('ma', {}).get('ma20', 'N/A')}
- MA60: {indicators.get('ma', {}).get('ma60', 'N/A')}
- MACD: {indicators.get('macd', {}).get('macd', 'N/A')}
- RSI: {indicators.get('rsi', 'N/A')}
- 量比: {indicators.get('volume_ratio', 'N/A')}

## 已识别信号
{', '.join(indicators.get('signals', [])) or '暂无明显信号'}

请输出 JSON 格式的分析结果，包含以下字段：
```json
{{
    "core_logic": "核心逻辑推演，约100字",
    "confidence": 0-100的置信度数值,
    "advice": "strong_buy/buy/hold/sell/strong_sell",
    "tags": ["标签1", "标签2", "标签3"],
    "risk_points": ["风险点1", "风险点2"],
    "key_levels": {{
        "support": 支撑位价格,
        "resistance": 阻力位价格
    }}
}}
```"""
        return prompt
    
    async def analyze_stock(
        self,
        stock_info: Dict,
        indicators: Dict,
        market: str = "CN",
        focus: AnalysisFocus = AnalysisFocus.TECHNICAL
    ) -> Dict:
        """
        调用 Gemini API 分析股票
        
        Args:
            stock_info: 股票基本信息
            indicators: 技术指标数据
            market: 市场类型 (CN/HK/US)
            focus: 分析侧重点
        
        Returns:
            分析结果字典
        """
        system_prompt = self._build_system_prompt(market, focus)
        analysis_prompt = self._build_analysis_prompt(stock_info, indicators, market)
        
        full_prompt = f"{system_prompt}\n\n{analysis_prompt}"
        
        try:
            # 调用 Gemini API
            response = await asyncio.to_thread(
                self.model.generate_content,
                full_prompt,
                generation_config=genai.types.GenerationConfig(
                    temperature=0.7,
                    max_output_tokens=1024,
                )
            )
            
            # 解析响应
            response_text = response.text
            
            # 尝试提取 JSON
            result = self._parse_json_response(response_text)
            
            if result:
                result["generated_at"] = datetime.now().isoformat()
                result["focus_type"] = focus.value
                return result
            else:
                # 如果无法解析 JSON，返回原始文本
                return {
                    "core_logic": response_text[:200],
                    "confidence": 50,
                    "advice": "hold",
                    "tags": [],
                    "risk_points": [],
                    "generated_at": datetime.now().isoformat(),
                    "focus_type": focus.value,
                    "raw_response": True
                }
                
        except Exception as e:
            return {
                "error": str(e),
                "core_logic": "分析请求失败，请检查 API Key 或网络连接",
                "confidence": 0,
                "advice": "hold",
                "tags": [],
                "generated_at": datetime.now().isoformat()
            }
    
    def _parse_json_response(self, text: str) -> Optional[Dict]:
        """
        从响应文本中提取 JSON
        """
        # 尝试直接解析
        try:
            return json.loads(text)
        except json.JSONDecodeError:
            pass
        
        # 尝试提取 ```json ... ``` 块
        import re
        json_match = re.search(r'```json\s*(.*?)\s*```', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(1))
            except json.JSONDecodeError:
                pass
        
        # 尝试提取 { ... } 块
        json_match = re.search(r'\{[^{}]*\}', text, re.DOTALL)
        if json_match:
            try:
                return json.loads(json_match.group(0))
            except json.JSONDecodeError:
                pass
        
        return None
    
    async def batch_analyze(
        self,
        stocks: List[Dict],
        market: str = "CN",
        focus: AnalysisFocus = AnalysisFocus.TECHNICAL,
        max_concurrent: int = 3
    ) -> List[Dict]:
        """
        批量分析股票
        
        Args:
            stocks: 股票列表，每个元素包含 stock_info 和 indicators
            market: 市场类型
            focus: 分析侧重点
            max_concurrent: 最大并发数
        """
        semaphore = asyncio.Semaphore(max_concurrent)
        
        async def analyze_with_semaphore(stock_data):
            async with semaphore:
                result = await self.analyze_stock(
                    stock_data["stock_info"],
                    stock_data["indicators"],
                    market,
                    focus
                )
                result["symbol"] = stock_data["stock_info"].get("symbol")
                return result
        
        tasks = [analyze_with_semaphore(stock) for stock in stocks]
        results = await asyncio.gather(*tasks, return_exceptions=True)
        
        # 处理异常
        processed_results = []
        for i, result in enumerate(results):
            if isinstance(result, Exception):
                processed_results.append({
                    "symbol": stocks[i]["stock_info"].get("symbol"),
                    "error": str(result),
                    "core_logic": "分析失败",
                    "confidence": 0
                })
            else:
                processed_results.append(result)
        
        return processed_results


def create_gemini_client(api_key: str, model: str = "gemini-1.5-flash") -> GeminiClient:
    """
    创建 Gemini 客户端的工厂函数
    """
    return GeminiClient(api_key, model)


# 示例用法
if __name__ == "__main__":
    async def test():
        # 需要设置有效的 API Key
        api_key = "YOUR_API_KEY"
        
        client = create_gemini_client(api_key)
        
        stock_info = {
            "symbol": "300033",
            "name": "同花顺",
            "current_price": 470.86,
            "change_pct": 3.5
        }
        
        indicators = {
            "ma": {"ma5": 465.0, "ma20": 450.0, "ma60": 420.0},
            "macd": {"macd": 5.2, "signal": 4.8, "histogram": 0.4},
            "rsi": 65.5,
            "volume_ratio": 2.01,
            "signals": ["放量突破", "MACD金叉", "多头排列"]
        }
        
        result = await client.analyze_stock(
            stock_info,
            indicators,
            market="CN",
            focus=AnalysisFocus.TECHNICAL
        )
        
        print("分析结果:", json.dumps(result, ensure_ascii=False, indent=2))
    
    asyncio.run(test())
