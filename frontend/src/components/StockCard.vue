<script setup>
import { computed } from 'vue'

const props = defineProps({
  stock: {
    type: Object,
    required: true
  }
})

const adviceClass = computed(() => {
  const classes = {
    strong_buy: 'bg-red-500 text-white',
    buy: 'bg-orange-500 text-white',
    hold: 'bg-gray-500 text-white',
    sell: 'bg-green-500 text-white',
    strong_sell: 'bg-green-700 text-white'
  }
  return classes[props.stock.advice] || classes.hold
})

const adviceText = computed(() => {
  const texts = {
    strong_buy: '强烈买入',
    buy: '买入',
    hold: '观望',
    sell: '卖出',
    strong_sell: '清仓'
  }
  return texts[props.stock.advice] || '观望'
})

const tagColors = ['tag-red', 'tag-blue', 'tag-purple', 'tag-yellow', 'tag-green']

function getTagColor(index) {
  return tagColors[index % tagColors.length]
}
</script>

<template>
  <div class="card overflow-hidden">
    <!-- 卡片头部 -->
    <div class="p-4 pb-3">
      <div class="flex items-start justify-between">
        <!-- 左侧：排名、代码、名称 -->
        <div class="flex items-center gap-3">
          <div class="w-8 h-8 rounded-full bg-primary-500 text-white flex items-center justify-center text-sm font-bold">
            1
          </div>
          <div>
            <div class="flex items-center gap-2">
              <span class="font-bold text-gray-800">{{ stock.symbol }}</span>
              <span 
                class="px-2 py-0.5 rounded text-xs font-medium"
                :class="adviceClass"
              >
                {{ adviceText }}
              </span>
            </div>
            <div class="text-sm text-gray-500">{{ stock.name }}</div>
          </div>
        </div>
        
        <!-- 右侧：AI评分 -->
        <div class="text-right">
          <div class="text-3xl font-bold text-red-500">{{ stock.ai_score }}</div>
          <div class="text-xs text-gray-400">综合评分</div>
        </div>
      </div>

      <!-- 标签 -->
      <div class="flex flex-wrap gap-1.5 mt-3">
        <span 
          v-for="(tag, index) in stock.tags?.slice(0, 6)" 
          :key="index"
          class="tag"
          :class="getTagColor(index)"
        >
          {{ tag }}
        </span>
      </div>
    </div>

    <!-- 价格区域 -->
    <div class="px-4 py-3 bg-gray-50 border-t border-b border-gray-100">
      <div class="grid grid-cols-3 gap-4">
        <!-- 当前价格 -->
        <div>
          <div class="text-xs text-gray-500 mb-1">当前价格</div>
          <div class="text-2xl font-bold text-red-500">
            {{ stock.current_price?.toFixed(2) }}<span class="text-sm">元</span>
          </div>
        </div>
        
        <!-- 止损价 -->
        <div>
          <div class="flex items-center gap-1 text-xs text-gray-500 mb-1">
            <span class="w-2 h-2 rounded-full border-2 border-gray-400"></span>
            止损
          </div>
          <div class="text-lg font-semibold text-gray-600">
            {{ stock.risk_control?.stop_loss_price?.toFixed(2) }}<span class="text-xs">元</span>
          </div>
        </div>
        
        <!-- 止盈价 -->
        <div>
          <div class="flex items-center gap-1 text-xs text-gray-500 mb-1">
            <span class="w-2 h-2 rounded-full bg-green-400"></span>
            止盈
          </div>
          <div class="text-lg font-semibold text-green-600">
            {{ stock.risk_control?.take_profit_price?.toFixed(2) }}<span class="text-xs">元</span>
          </div>
        </div>
      </div>
    </div>

    <!-- 操作建议 -->
    <div class="px-4 py-3">
      <button class="w-full btn btn-primary mb-3">
        立即买入
      </button>
      <p class="text-sm text-gray-600">{{ stock.advice_text }}</p>
    </div>

    <!-- 详细指标 -->
    <div class="px-4 py-3 bg-blue-50 border-t border-blue-100">
      <div class="grid grid-cols-4 gap-2 text-center text-sm">
        <div>
          <div class="text-gray-500">建议周期</div>
          <div class="font-semibold text-gray-800">{{ stock.hold_period || '短线' }}</div>
          <div class="text-xs text-gray-400">1-2周</div>
        </div>
        <div>
          <div class="text-gray-500">预期收益</div>
          <div class="font-semibold text-red-500">+{{ stock.expected_return || 15 }}%</div>
          <div class="text-xs text-gray-400">目标¥{{ (stock.current_price * (1 + (stock.expected_return || 15) / 100)).toFixed(0) }}</div>
        </div>
        <div>
          <div class="text-gray-500">止损空间</div>
          <div class="font-semibold text-green-600">{{ stock.stop_loss_space || 5 }}%</div>
          <div class="text-xs text-gray-400">盈亏比{{ stock.risk_reward_ratio || '3.0:1' }}</div>
        </div>
        <div>
          <div class="text-gray-500">操作策略</div>
          <div class="font-semibold text-gray-800">短线持有</div>
          <div class="text-xs text-gray-400">目标{{ stock.expected_return || 15 }}%·止损{{ stock.stop_loss_space || 5 }}%</div>
        </div>
      </div>
    </div>

    <!-- 技术指标 -->
    <div class="px-4 py-3 border-t border-gray-100">
      <div class="grid grid-cols-3 gap-4 text-sm">
        <div class="text-center">
          <div class="flex items-center justify-center gap-1 text-primary-600 mb-1">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 7h8m0 0v8m0-8l-8 8-4-4-6 6" />
            </svg>
            连续流入
          </div>
          <div class="text-xl font-bold text-primary-600">{{ stock.technical?.consecutive_inflow_days || 0 }}日</div>
        </div>
        <div class="text-center">
          <div class="flex items-center justify-center gap-1 text-gray-500 mb-1">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9 19v-6a2 2 0 00-2-2H5a2 2 0 00-2 2v6a2 2 0 002 2h2a2 2 0 002-2zm0 0V9a2 2 0 012-2h2a2 2 0 012 2v10m-6 0a2 2 0 002 2h2a2 2 0 002-2m0 0V5a2 2 0 012-2h2a2 2 0 012 2v14a2 2 0 01-2 2h-2a2 2 0 01-2-2z" />
            </svg>
            20日涨幅
          </div>
          <div class="text-xl font-bold" :class="(stock.change_20d_pct || 0) >= 0 ? 'text-red-500' : 'text-green-500'">
            {{ (stock.change_20d_pct || 0) >= 0 ? '+' : '' }}{{ (stock.change_20d_pct || 0).toFixed(2) }}%
          </div>
        </div>
        <div class="text-center">
          <div class="flex items-center justify-center gap-1 text-gray-500 mb-1">
            <svg class="w-4 h-4" fill="none" stroke="currentColor" viewBox="0 0 24 24">
              <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M13 10V3L4 14h7v7l9-11h-7z" />
            </svg>
            量比
          </div>
          <div class="text-xl font-bold text-orange-500">{{ stock.technical?.volume_ratio?.toFixed(2) || '0.00' }}</div>
        </div>
      </div>
    </div>

    <!-- AI 核心逻辑 -->
    <div v-if="stock.ai_analysis" class="px-4 py-3 bg-gradient-to-r from-purple-50 to-blue-50 border-t border-purple-100">
      <div class="flex items-start gap-2">
        <svg class="w-5 h-5 text-purple-500 flex-shrink-0 mt-0.5" fill="none" stroke="currentColor" viewBox="0 0 24 24">
          <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.663 17h4.673M12 3v1m6.364 1.636l-.707.707M21 12h-1M4 12H3m3.343-5.657l-.707-.707m2.828 9.9a5 5 0 117.072 0l-.548.547A3.374 3.374 0 0014 18.469V19a2 2 0 11-4 0v-.531c0-.895-.356-1.754-.988-2.386l-.548-.547z" />
        </svg>
        <div>
          <div class="text-sm font-medium text-purple-700 mb-1">核心逻辑</div>
          <p class="text-sm text-gray-700 leading-relaxed">{{ stock.ai_analysis.core_logic }}</p>
        </div>
      </div>
    </div>
  </div>
</template>
