# Alpha30 - 智能选股分析系统

Alpha30 是一个基于 AI 的智能选股分析系统，支持 A股、港股、美股跨市场分析，目标实现年化 30% 收益。

## 功能特性

- **多市场支持**: A股、港股、美股数据接入
- **技术指标分析**: MA、MACD、RSI、KDJ、BOLL 等指标计算
- **AI 智能分析**: 集成 Gemini API 进行深度股票分析
- **风险控制**: 自动计算止损/止盈价位
- **跨市场策略**: 
  - A股: 动量突破 + 政策共振 (进攻型)
  - 港股: 低估值均值回归 + 高股息 (防御型)
  - 美股: 科技趋势跟随 + PEG估值 (成长型)

## 技术栈

### 后端
- Python 3.9+
- FastAPI
- AkShare (A股数据源)
- yfinance (港股/美股数据源)
- Google Generative AI (Gemini API)

### 前端
- Vue 3 + Composition API
- Vite
- Tailwind CSS
- Pinia (状态管理)
- Axios

## 快速开始

### 后端启动

```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload --port 8000
```

### 前端启动

```bash
cd frontend
npm install
npm run dev
```

访问 http://localhost:5173 即可使用。

## 配置说明

1. 在「配置中心」页面配置 Gemini API Key
2. 选择分析偏好（技术面/基本面/宏观）
3. 在「股票数据测试」区域可测试数据源连接

## API 文档

启动后端后访问 http://localhost:8000/docs 查看 Swagger API 文档。

## License

MIT
