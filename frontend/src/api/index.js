import axios from 'axios'

const api = axios.create({
  baseURL: '/api/v1',
  timeout: 30000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 响应拦截器
api.interceptors.response.use(
  response => response.data,
  error => {
    console.error('API Error:', error)
    return Promise.reject(error)
  }
)

export default api

// ============== 市场 API ==============
export const marketApi = {
  // 获取市场概览
  getOverview(market = 'CN') {
    return api.get('/market/overview', { params: { market } })
  },
  // 获取热点板块
  getHotSectors(market = 'CN') {
    return api.get('/market/hot-sectors', { params: { market } })
  }
}

// ============== 股票 API ==============
export const stockApi = {
  // 获取股票列表
  getStockList(params = {}) {
    return api.get('/stocks', { params })
  },
  // 获取个股详情
  getStockDetail(symbol, market = 'CN') {
    return api.get(`/stocks/${symbol}`, { params: { market } })
  }
}

// ============== 分析 API ==============
export const analysisApi = {
  // AI 分析
  analyzeStock(data) {
    return api.post('/analysis', data)
  }
}

// ============== 配置 API ==============
export const configApi = {
  // 获取配置
  getConfig() {
    return api.get('/config')
  },
  // 更新配置
  updateConfig(data) {
    return api.post('/config', data)
  }
}
