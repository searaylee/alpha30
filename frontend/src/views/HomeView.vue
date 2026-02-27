<script setup>
import { computed } from 'vue'
import { useAppStore } from '@/stores/app'
import MarketSelector from '@/components/MarketSelector.vue'
import MarketOverview from '@/components/MarketOverview.vue'
import HotSectors from '@/components/HotSectors.vue'
import StockTabs from '@/components/StockTabs.vue'
import StockCard from '@/components/StockCard.vue'

const store = useAppStore()

const stocks = computed(() => store.stockList)
const loading = computed(() => store.loading)
</script>

<template>
  <div class="space-y-4">
    <!-- 市场选择器 -->
    <MarketSelector />

    <!-- 加载状态 -->
    <div v-if="loading" class="flex justify-center py-8">
      <div class="flex items-center gap-2 text-gray-500">
        <svg class="animate-spin h-5 w-5" fill="none" viewBox="0 0 24 24">
          <circle class="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" stroke-width="4"></circle>
          <path class="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
        </svg>
        <span>加载中...</span>
      </div>
    </div>

    <template v-else>
      <!-- 市场概览 -->
      <MarketOverview />

      <!-- 热点板块 -->
      <HotSectors />

      <!-- 股票筛选标签 -->
      <StockTabs />

      <!-- 股票卡片列表 -->
      <div class="space-y-4">
        <StockCard 
          v-for="stock in stocks" 
          :key="stock.symbol" 
          :stock="stock" 
        />
        
        <!-- 空状态 -->
        <div v-if="stocks.length === 0" class="card p-8 text-center text-gray-500">
          <svg class="w-12 h-12 mx-auto mb-4 text-gray-300" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M9.172 16.172a4 4 0 015.656 0M9 10h.01M15 10h.01M12 12h.01M12 12h.01M21 12a9 9 0 11-18 0 9 9 0 0118 0z" />
          </svg>
          <p>暂无推荐股票</p>
          <p class="text-sm mt-1">请稍后刷新或调整筛选条件</p>
        </div>
      </div>
    </template>
  </div>
</template>
