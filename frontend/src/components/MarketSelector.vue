<script setup>
import { computed } from 'vue'
import { useAppStore } from '@/stores/app'

const store = useAppStore()

const markets = [
  { code: 'CN', name: 'A股' },
  { code: 'HK', name: '港股通' },
  { code: 'US', name: '美股' }
]

const currentMarket = computed(() => store.currentMarket)

function selectMarket(code) {
  store.switchMarket(code)
}

async function refresh() {
  await store.fetchMarketData()
  await store.fetchStockList()
}
</script>

<template>
  <div class="flex items-center justify-between">
    <!-- 市场选择 -->
    <div class="flex items-center gap-2">
      <svg class="w-5 h-5 text-gray-400" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M3.055 11H5a2 2 0 012 2v1a2 2 0 002 2 2 2 0 012 2v2.945M8 3.935V5.5A2.5 2.5 0 0010.5 8h.5a2 2 0 012 2 2 2 0 104 0 2 2 0 012-2h1.064M15 20.488V18a2 2 0 012-2h3.064M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
      </svg>
      <span class="text-sm text-gray-500">选择市场：</span>
      
      <div class="flex gap-1 bg-gray-100 p-1 rounded-full">
        <button
          v-for="market in markets"
          :key="market.code"
          @click="selectMarket(market.code)"
          class="market-tab"
          :class="currentMarket === market.code ? 'market-tab-active' : 'market-tab-inactive'"
        >
          {{ market.name }}
        </button>
      </div>
    </div>

    <!-- 刷新按钮 -->
    <button 
      @click="refresh"
      class="flex items-center gap-1.5 px-3 py-1.5 bg-primary-500 text-white text-sm rounded-lg hover:bg-primary-600 transition-colors"
      :class="{ 'opacity-50 cursor-not-allowed': store.loading }"
      :disabled="store.loading"
    >
      <svg 
        class="w-4 h-4" 
        :class="{ 'animate-spin': store.loading }"
        fill="none" 
        stroke="currentColor" 
        viewBox="0 0 24 24"
      >
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M4 4v5h.582m15.356 2A8.001 8.001 0 004.582 9m0 0H9m11 11v-5h-.581m0 0a8.003 8.003 0 01-15.357-2m15.357 2H15" />
      </svg>
      刷新中
    </button>
  </div>

  <!-- 数据源提示 -->
  <div class="flex items-center gap-4 text-xs text-gray-400 mt-2">
    <span class="flex items-center gap-1">
      <span class="w-1.5 h-1.5 bg-green-400 rounded-full animate-pulse"></span>
      加载中...
    </span>
    <span>数据源：本地数据</span>
  </div>
</template>
