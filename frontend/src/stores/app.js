import { defineStore } from 'pinia'
import { ref, computed } from 'vue'
import { marketApi, stockApi, configApi } from '@/api'

export const useAppStore = defineStore('app', () => {
  // 状态
  const currentMarket = ref('CN')
  const marketOverview = ref(null)
  const hotSectors = ref([])
  const stockList = ref([])
  const loading = ref(false)
  const error = ref(null)
  
  // 用户配置
  const userConfig = ref({
    geminiConfigured: false,
    geminiKeyMasked: null,
    analysisFocus: 'technical'
  })

  // 计算属性
  const marketName = computed(() => {
    const names = { CN: 'A股', HK: '港股通', US: '美股' }
    return names[currentMarket.value] || 'A股'
  })

  // 切换市场
  async function switchMarket(market) {
    currentMarket.value = market
    await fetchMarketData()
  }

  // 获取市场数据
  async function fetchMarketData() {
    loading.value = true
    error.value = null
    try {
      const [overview, sectors] = await Promise.all([
        marketApi.getOverview(currentMarket.value),
        marketApi.getHotSectors(currentMarket.value)
      ])
      marketOverview.value = overview
      hotSectors.value = sectors
    } catch (e) {
      error.value = e.message || '获取数据失败'
      console.error('获取市场数据失败:', e)
    } finally {
      loading.value = false
    }
  }

  // 获取股票列表
  async function fetchStockList(params = {}) {
    loading.value = true
    try {
      const data = await stockApi.getStockList({
        market: currentMarket.value,
        ...params
      })
      stockList.value = data.stocks || []
      return data
    } catch (e) {
      error.value = e.message
      return null
    } finally {
      loading.value = false
    }
  }

  // 获取配置
  async function fetchConfig() {
    try {
      const config = await configApi.getConfig()
      userConfig.value = {
        geminiConfigured: config.gemini_configured,
        geminiKeyMasked: config.gemini_key_masked || null,
        analysisFocus: config.analysis_focus
      }
    } catch (e) {
      console.error('获取配置失败:', e)
    }
  }

  // 更新配置
  async function updateConfig(config) {
    try {
      await configApi.updateConfig(config)
      await fetchConfig()
      return true
    } catch (e) {
      console.error('更新配置失败:', e)
      return false
    }
  }

  return {
    // 状态
    currentMarket,
    marketOverview,
    hotSectors,
    stockList,
    loading,
    error,
    userConfig,
    // 计算属性
    marketName,
    // 方法
    switchMarket,
    fetchMarketData,
    fetchStockList,
    fetchConfig,
    updateConfig
  }
})
