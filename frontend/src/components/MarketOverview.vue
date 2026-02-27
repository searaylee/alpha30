<script setup>
import { computed } from 'vue'
import { useAppStore } from '@/stores/app'

const store = useAppStore()

const overview = computed(() => store.marketOverview || {
  scanned_stocks: 0,
  signal_count: 0,
  strong_buy_count: 0,
  buy_count: 0,
  sentiment: '加载中',
  activity_index: 0,
  emotion_index: 0
})
</script>

<template>
  <div class="card p-4">
    <!-- 统计数据 -->
    <div class="grid grid-cols-4 gap-4 text-center">
      <div>
        <div class="text-2xl font-bold text-gray-800">{{ overview.scanned_stocks }}</div>
        <div class="text-xs text-gray-500">扫描股票</div>
      </div>
      <div>
        <div class="text-2xl font-bold text-primary-600">{{ overview.signal_count }}</div>
        <div class="text-xs text-gray-500">生成信号</div>
      </div>
      <div>
        <div class="text-2xl font-bold text-red-500">{{ overview.strong_buy_count }}</div>
        <div class="text-xs text-gray-500">强烈买入</div>
      </div>
      <div>
        <div class="text-2xl font-bold text-orange-500">{{ overview.buy_count }}</div>
        <div class="text-xs text-gray-500">建议买入</div>
      </div>
    </div>

    <!-- 市场情绪 -->
    <div class="grid grid-cols-3 gap-4 mt-4 pt-4 border-t border-gray-100">
      <div class="text-center">
        <div 
          class="inline-flex items-center px-3 py-1 rounded-full text-sm font-medium"
          :class="{
            'bg-red-100 text-red-700': overview.sentiment === '偏多',
            'bg-green-100 text-green-700': overview.sentiment === '偏空',
            'bg-gray-100 text-gray-700': overview.sentiment === '震荡'
          }"
        >
          {{ overview.sentiment }}
        </div>
        <div class="text-xs text-gray-500 mt-1">市场情绪</div>
      </div>
      <div class="text-center">
        <div class="text-xl font-bold text-primary-600">{{ overview.activity_index }}%</div>
        <div class="text-xs text-gray-500">游资活跃度</div>
      </div>
      <div class="text-center">
        <div class="text-xl font-bold text-gray-800">{{ overview.emotion_index }}</div>
        <div class="text-xs text-gray-500">情绪指数</div>
      </div>
    </div>
  </div>
</template>
