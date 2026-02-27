<script setup>
import { ref, onMounted, computed } from 'vue'
import { useAppStore } from '@/stores/app'
import api from '@/api'

const store = useAppStore()

// Gemini 配置
const geminiApiKey = ref('')
const showApiKey = ref(false)
const isEditingKey = ref(false)
const analysisFocus = ref('technical')
const saving = ref(false)
const message = ref('')

// 连接状态: null | 'testing' | 'connected' | 'invalid' | 'error' | 'not_configured'
const connectionStatus = ref(null)
const connectionMessage = ref('')

// 数据源状态
const datasourceStatus = ref(null)
const checkingDatasource = ref(false)

// 股票测试
const testSymbol = ref('')
const testMarket = ref('CN')
const testing = ref(false)
const testResult = ref(null)

const focusOptions = [
  { value: 'technical', label: '偏技术面', desc: '关注量价关系、技术形态' },
  { value: 'fundamental', label: '偏基本面', desc: '关注估值、盈利能力' },
  { value: 'macro', label: '偏宏观', desc: '关注政策、行业趋势' }
]

const marketOptions = [
  { value: 'CN', label: 'A股', placeholder: '如: 300033, 600519' },
  { value: 'HK', label: '港股', placeholder: '如: 0700, 9988' },
  { value: 'US', label: '美股', placeholder: '如: AAPL, TSLA' }
]

const isKeyConfigured = computed(() => store.userConfig.geminiConfigured)
const maskedKey = computed(() => store.userConfig.geminiKeyMasked)

onMounted(async () => {
  await Promise.all([
    checkDatasourceStatus(),
    store.fetchConfig()
  ])
  // 初始加载后，如果已配置 Key，自动检测连接
  if (isKeyConfigured.value) {
    await testGeminiConnection()
  }
})

async function checkDatasourceStatus() {
  checkingDatasource.value = true
  try {
    datasourceStatus.value = await api.post('/datasource/check')
  } catch (e) {
    console.error('检测数据源失败:', e)
  } finally {
    checkingDatasource.value = false
  }
}

async function testGeminiConnection() {
  connectionStatus.value = 'testing'
  connectionMessage.value = '正在检测连接...'
  try {
    const result = await api.post('/gemini/test')
    connectionStatus.value = result.status
    connectionMessage.value = result.message
  } catch (e) {
    connectionStatus.value = 'error'
    connectionMessage.value = '连接检测失败: ' + (e.message || '网络错误')
  }
}

function startEditKey() {
  isEditingKey.value = true
  geminiApiKey.value = ''
}

function cancelEditKey() {
  isEditingKey.value = false
  geminiApiKey.value = ''
}

async function saveConfig() {
  saving.value = true
  message.value = ''
  
  try {
    const configPayload = {
      analysis_focus: analysisFocus.value
    }
    // 只有在编辑模式且有输入时才更新 key
    if (isEditingKey.value && geminiApiKey.value) {
      configPayload.gemini_api_key = geminiApiKey.value
    }
    
    const success = await store.updateConfig(configPayload)
    
    if (success) {
      message.value = '配置保存成功'
      isEditingKey.value = false
      geminiApiKey.value = ''
      // 保存后自动检测连接
      if (isKeyConfigured.value) {
        await testGeminiConnection()
      }
    } else {
      message.value = '保存失败，请重试'
    }
  } catch (e) {
    message.value = '保存失败: ' + e.message
  } finally {
    saving.value = false
  }
}

async function testDatasource() {
  if (!testSymbol.value.trim()) {
    testResult.value = { success: false, error: '请输入股票代码' }
    return
  }
  
  testing.value = true
  testResult.value = null
  
  try {
    testResult.value = await api.post('/datasource/test', {
      symbol: testSymbol.value.trim().toUpperCase(),
      market: testMarket.value
    })
  } catch (e) {
    testResult.value = { success: false, error: e.message || '测试失败' }
  } finally {
    testing.value = false
  }
}

async function analyzeStock() {
  if (!testSymbol.value.trim()) {
    testResult.value = { success: false, error: '请输入股票代码' }
    return
  }
  
  testing.value = true
  testResult.value = null
  
  try {
    const result = await api.post(`/stocks/${testSymbol.value.trim().toUpperCase()}/analyze?market=${testMarket.value}&focus=${analysisFocus.value}`)
    testResult.value = {
      success: true,
      data: result,
      isAnalysis: true
    }
  } catch (e) {
    testResult.value = { success: false, error: e.response?.data?.detail || e.message || '分析失败' }
  } finally {
    testing.value = false
  }
}
</script>

<template>
  <div class="max-w-3xl mx-auto space-y-6 pb-20">
    <h1 class="text-2xl font-bold text-gray-800">配置中心</h1>

    <!-- 数据源状态 -->
    <div class="card p-6">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-semibold">数据源状态</h2>
        <button 
          @click="checkDatasourceStatus"
          :disabled="checkingDatasource"
          class="btn btn-secondary text-sm"
        >
          <svg v-if="checkingDatasource" class="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
            <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
            <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
          </svg>
          {{ checkingDatasource ? '检测中...' : '重新检测' }}
        </button>
      </div>
      
      <div v-if="datasourceStatus" class="space-y-3">
        <!-- AkShare -->
        <div class="flex items-center justify-between p-3 rounded-lg" :class="datasourceStatus.akshare?.available ? 'bg-green-50' : 'bg-red-50'">
          <div>
            <div class="flex items-center gap-2">
              <span class="w-2 h-2 rounded-full" :class="datasourceStatus.akshare?.available ? 'bg-green-500' : 'bg-red-500'"></span>
              <span class="font-medium">AkShare</span>
              <span class="text-xs px-2 py-0.5 rounded" :class="datasourceStatus.akshare?.available ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'">
                {{ datasourceStatus.akshare?.available ? '可用' : '不可用' }}
              </span>
            </div>
            <p class="text-xs text-gray-500 mt-1">{{ datasourceStatus.akshare?.description }}</p>
            <p v-if="datasourceStatus.akshare?.error" class="text-xs text-red-600 mt-1">{{ datasourceStatus.akshare?.error }}</p>
          </div>
        </div>
        
        <!-- yfinance -->
        <div class="flex items-center justify-between p-3 rounded-lg" :class="datasourceStatus.yfinance?.available ? 'bg-green-50' : 'bg-red-50'">
          <div>
            <div class="flex items-center gap-2">
              <span class="w-2 h-2 rounded-full" :class="datasourceStatus.yfinance?.available ? 'bg-green-500' : 'bg-red-500'"></span>
              <span class="font-medium">yfinance</span>
              <span class="text-xs px-2 py-0.5 rounded" :class="datasourceStatus.yfinance?.available ? 'bg-green-100 text-green-700' : 'bg-red-100 text-red-700'">
                {{ datasourceStatus.yfinance?.available ? '可用' : '不可用' }}
              </span>
            </div>
            <p class="text-xs text-gray-500 mt-1">{{ datasourceStatus.yfinance?.description }}</p>
            <p v-if="datasourceStatus.yfinance?.error" class="text-xs text-red-600 mt-1">{{ datasourceStatus.yfinance?.error }}</p>
          </div>
        </div>
        
        <p v-if="datasourceStatus.last_check" class="text-xs text-gray-400">
          上次检测: {{ new Date(datasourceStatus.last_check).toLocaleString() }}
        </p>
      </div>
      
      <div v-else class="text-gray-500 text-sm">
        加载中...
      </div>
    </div>

    <!-- 股票数据测试 -->
    <div class="card p-6">
      <h2 class="text-lg font-semibold mb-4">股票数据测试</h2>
      
      <div class="space-y-4">
        <div class="grid grid-cols-1 md:grid-cols-3 gap-4">
          <!-- 市场选择 -->
          <div>
            <label class="block text-sm font-medium text-gray-700 mb-1">市场</label>
            <select v-model="testMarket" class="w-full px-3 py-2 border border-gray-300 rounded-lg">
              <option v-for="m in marketOptions" :key="m.value" :value="m.value">{{ m.label }}</option>
            </select>
          </div>
          
          <!-- 股票代码 -->
          <div class="md:col-span-2">
            <label class="block text-sm font-medium text-gray-700 mb-1">股票代码</label>
            <input 
              v-model="testSymbol"
              type="text"
              :placeholder="marketOptions.find(m => m.value === testMarket)?.placeholder"
              class="w-full px-3 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              @keyup.enter="testDatasource"
            />
          </div>
        </div>
        
        <div class="flex gap-3">
          <button 
            @click="testDatasource"
            :disabled="testing"
            class="btn btn-secondary"
          >
            <svg v-if="testing" class="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
            </svg>
            获取数据
          </button>
          
          <button 
            @click="analyzeStock"
            :disabled="testing"
            class="btn btn-primary"
          >
            <svg v-if="testing" class="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
            </svg>
            AI 分析
          </button>
        </div>
        
        <!-- 测试结果 -->
        <div v-if="testResult" class="mt-4">
          <div v-if="testResult.success" class="p-4 bg-green-50 rounded-lg border border-green-200">
            <div class="flex items-center gap-2 text-green-700 font-medium mb-2">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
              </svg>
              {{ testResult.isAnalysis ? 'AI 分析结果' : '数据获取成功' }}
            </div>
            
            <!-- 分析结果 -->
            <div v-if="testResult.isAnalysis && testResult.data" class="space-y-3">
              <div class="grid grid-cols-2 gap-4 text-sm">
                <div>
                  <span class="text-gray-500">股票名称:</span>
                  <span class="ml-2 font-medium">{{ testResult.data.name }}</span>
                </div>
                <div>
                  <span class="text-gray-500">当前价格:</span>
                  <span class="ml-2 font-medium">{{ testResult.data.current_price }}</span>
                </div>
                <div>
                  <span class="text-gray-500">涨跌幅:</span>
                  <span class="ml-2 font-medium" :class="testResult.data.change_pct >= 0 ? 'text-red-500' : 'text-green-500'">
                    {{ testResult.data.change_pct >= 0 ? '+' : '' }}{{ testResult.data.change_pct?.toFixed(2) }}%
                  </span>
                </div>
                <div>
                  <span class="text-gray-500">Gemini:</span>
                  <span class="ml-2" :class="testResult.data.gemini_enabled ? 'text-green-600' : 'text-yellow-600'">
                    {{ testResult.data.gemini_enabled ? '已启用' : '未配置' }}
                  </span>
                </div>
              </div>
              
              <div v-if="testResult.data.analysis" class="p-3 bg-white rounded border">
                <div class="text-sm font-medium text-gray-700 mb-1">分析结论:</div>
                <p class="text-sm text-gray-600">{{ testResult.data.analysis.core_logic }}</p>
                <div v-if="testResult.data.analysis.confidence" class="mt-2 text-xs text-gray-500">
                  置信度: {{ testResult.data.analysis.confidence }}%
                </div>
                <div v-if="testResult.data.analysis.note" class="mt-2 text-xs text-yellow-600">
                  {{ testResult.data.analysis.note }}
                </div>
              </div>
            </div>
            
            <!-- 原始数据 -->
            <div v-else class="text-sm">
              <pre class="bg-white p-3 rounded border overflow-x-auto text-xs">{{ JSON.stringify(testResult.data, null, 2) }}</pre>
            </div>
          </div>
          
          <div v-else class="p-4 bg-red-50 rounded-lg border border-red-200">
            <div class="flex items-center gap-2 text-red-700 font-medium">
              <svg class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M6 18L18 6M6 6l12 12" />
              </svg>
              测试失败
            </div>
            <p class="text-sm text-red-600 mt-1">{{ testResult.error }}</p>
          </div>
        </div>
      </div>
    </div>

    <!-- Gemini API 配置 -->
    <div class="card p-6">
      <div class="flex items-center justify-between mb-4">
        <h2 class="text-lg font-semibold">Gemini API 设置</h2>
        <!-- 连接状态指示器 -->
        <div v-if="connectionStatus" class="flex items-center gap-2 text-sm">
          <!-- 检测中 -->
          <template v-if="connectionStatus === 'testing'">
            <svg class="animate-spin h-4 w-4 text-blue-500" fill="none" viewBox="0 0 24 24">
              <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
              <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
            </svg>
            <span class="text-blue-600">检测中...</span>
          </template>
          <!-- 已连接 -->
          <template v-else-if="connectionStatus === 'connected'">
            <span class="flex h-2.5 w-2.5 rounded-full bg-green-500"></span>
            <span class="text-green-600">已连接</span>
          </template>
          <!-- 无效 -->
          <template v-else-if="connectionStatus === 'invalid'">
            <span class="flex h-2.5 w-2.5 rounded-full bg-red-500"></span>
            <span class="text-red-600">Key 无效</span>
          </template>
          <!-- 错误 -->
          <template v-else-if="connectionStatus === 'error'">
            <span class="flex h-2.5 w-2.5 rounded-full bg-yellow-500"></span>
            <span class="text-yellow-600">连接异常</span>
          </template>
          <!-- 未配置 -->
          <template v-else-if="connectionStatus === 'not_configured'">
            <span class="flex h-2.5 w-2.5 rounded-full bg-gray-400"></span>
            <span class="text-gray-500">未配置</span>
          </template>
        </div>
      </div>
      
      <div class="space-y-4">
        <div>
          <label class="block text-sm font-medium text-gray-700 mb-1">
            API Key
          </label>
          
          <!-- 已配置状态：显示掩码 Key -->
          <div v-if="isKeyConfigured && !isEditingKey">
            <div class="flex items-center gap-3">
              <div class="flex-1 px-3 py-2 bg-gray-50 border border-gray-200 rounded-lg text-gray-600 font-mono text-sm tracking-wider">
                {{ maskedKey || '••••••••••••' }}
              </div>
              <button 
                type="button"
                @click="startEditKey"
                class="px-3 py-2 text-sm text-blue-600 hover:text-blue-700 border border-blue-200 hover:bg-blue-50 rounded-lg transition-colors"
              >
                更换
              </button>
              <button 
                type="button"
                @click="testGeminiConnection"
                :disabled="connectionStatus === 'testing'"
                class="px-3 py-2 text-sm text-gray-600 hover:text-gray-700 border border-gray-200 hover:bg-gray-50 rounded-lg transition-colors"
              >
                重新检测
              </button>
            </div>
            <!-- 连接详细信息 -->
            <p v-if="connectionMessage" class="mt-2 text-xs" :class="{
              'text-green-600': connectionStatus === 'connected',
              'text-red-600': connectionStatus === 'invalid',
              'text-yellow-600': connectionStatus === 'error',
              'text-blue-600': connectionStatus === 'testing',
              'text-gray-500': connectionStatus === 'not_configured'
            }">
              {{ connectionMessage }}
            </p>
          </div>
          
          <!-- 编辑状态：输入框 -->
          <div v-else>
            <div class="relative">
              <input 
                v-model="geminiApiKey"
                :type="showApiKey ? 'text' : 'password'"
                placeholder="输入你的 Gemini API Key"
                autocomplete="off"
                spellcheck="false"
                class="w-full px-3 py-2 pr-10 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
              />
              <button 
                type="button"
                @click="showApiKey = !showApiKey"
                class="absolute inset-y-0 right-0 flex items-center pr-3 text-gray-400 hover:text-gray-600"
              >
                <svg v-if="showApiKey" class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13.875 18.825A10.05 10.05 0 0112 19c-4.478 0-8.268-2.943-9.543-7a9.97 9.97 0 011.563-3.029m5.858.908a3 3 0 114.243 4.243M9.878 9.878l4.242 4.242M9.88 9.88l-3.29-3.29m7.532 7.532l3.29 3.29M3 3l3.59 3.59m0 0A9.953 9.953 0 0112 5c4.478 0 8.268 2.943 9.543 7a10.025 10.025 0 01-4.132 5.411m0 0L21 21" />
                </svg>
                <svg v-else class="w-5 h-5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M15 12a3 3 0 11-6 0 3 3 0 016 0z" />
                  <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M2.458 12C3.732 7.943 7.523 5 12 5c4.478 0 8.268 2.943 9.542 7-1.274 4.057-5.064 7-9.542 7-4.477 0-8.268-2.943-9.542-7z" />
                </svg>
              </button>
            </div>
            <div class="flex items-center justify-between mt-1">
              <p class="text-xs text-gray-500">
                <span v-if="!isKeyConfigured" class="text-yellow-600">未配置 - 需要配置后才能使用 AI 分析功能</span>
                <span v-else class="text-gray-500">输入新的 Key 并保存以更换</span>
              </p>
              <button 
                v-if="isKeyConfigured && isEditingKey"
                type="button"
                @click="cancelEditKey"
                class="text-xs text-gray-500 hover:text-gray-700"
              >
                取消更换
              </button>
            </div>
          </div>
        </div>

        <div>
          <label class="block text-sm font-medium text-gray-700 mb-2">
            分析偏好
          </label>
          <div class="grid grid-cols-1 md:grid-cols-3 gap-3">
            <label 
              v-for="option in focusOptions" 
              :key="option.value"
              class="relative flex cursor-pointer rounded-lg border p-4 hover:bg-gray-50"
              :class="analysisFocus === option.value ? 'border-primary-500 bg-primary-50' : 'border-gray-200'"
            >
              <input 
                type="radio" 
                v-model="analysisFocus" 
                :value="option.value"
                class="sr-only"
              />
              <div class="flex flex-col">
                <span class="font-medium text-gray-900">{{ option.label }}</span>
                <span class="text-xs text-gray-500 mt-1">{{ option.desc }}</span>
              </div>
            </label>
          </div>
        </div>
      </div>
    </div>

    <!-- 保存按钮 -->
    <div class="flex items-center gap-4">
      <button 
        @click="saveConfig"
        :disabled="saving"
        class="btn btn-primary"
      >
        <svg v-if="saving" class="animate-spin -ml-1 mr-2 h-4 w-4" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4z"></path>
        </svg>
        {{ saving ? '保存中...' : '保存配置' }}
      </button>
      
      <span v-if="message" :class="message.includes('成功') ? 'text-green-600' : 'text-red-600'" class="text-sm">
        {{ message }}
      </span>
    </div>

    <!-- 市场策略说明 -->
    <div class="card p-6">
      <h2 class="text-lg font-semibold mb-4">跨市场策略说明</h2>
      
      <div class="space-y-4 text-sm text-gray-600">
        <div class="p-4 bg-red-50 rounded-lg border border-red-100">
          <h3 class="font-semibold text-red-700">A股 - 动量突破策略</h3>
          <p class="mt-1">关注量比、均线突破、主力资金流入，止损位: -8%</p>
        </div>
        
        <div class="p-4 bg-blue-50 rounded-lg border border-blue-100">
          <h3 class="font-semibold text-blue-700">港股 - 低估值均值回归</h3>
          <p class="mt-1">关注股息率、南向资金、AH溢价收敛，止损位: -10%</p>
        </div>
        
        <div class="p-4 bg-purple-50 rounded-lg border border-purple-100">
          <h3 class="font-semibold text-purple-700">美股 - 科技趋势跟随</h3>
          <p class="mt-1">关注PEG估值、盈利增长、产业趋势，移动止盈: 15%回撤</p>
        </div>
      </div>
    </div>
  </div>
</template>
