<script setup>
import { ref } from 'vue'

const activeTab = ref('recommend')
const activeFilter = ref('strong_buy')

const tabs = [
  { key: 'recommend', label: '推荐', icon: 'chart' },
  { key: 'portfolio', label: '组合', icon: 'folder' },
  { key: 'history', label: '历史', icon: 'clock' },
  { key: 'simulation', label: '模拟', icon: 'play' },
  { key: 'subscribe', label: '订阅', icon: 'bell' }
]

const filters = [
  { key: 'strong_buy', label: '强烈买入', count: 9, color: 'red' },
  { key: 'buy', label: '买入', count: 0, color: 'green' }
]
</script>

<template>
  <div class="space-y-3">
    <!-- 主标签页 -->
    <div class="flex items-center gap-1 border-b border-gray-200 overflow-x-auto">
      <button
        v-for="tab in tabs"
        :key="tab.key"
        @click="activeTab = tab.key"
        class="flex items-center gap-1.5 px-4 py-2.5 text-sm font-medium whitespace-nowrap transition-colors border-b-2 -mb-px"
        :class="activeTab === tab.key 
          ? 'text-gray-800 border-gray-800' 
          : 'text-gray-500 border-transparent hover:text-gray-700'"
      >
        {{ tab.label }}
      </button>
    </div>

    <!-- 筛选标签 -->
    <div class="flex items-center gap-2">
      <button
        v-for="filter in filters"
        :key="filter.key"
        @click="activeFilter = filter.key"
        class="inline-flex items-center gap-1 px-3 py-1 rounded-full text-sm font-medium transition-colors"
        :class="activeFilter === filter.key
          ? (filter.color === 'red' ? 'bg-red-500 text-white' : 'bg-green-500 text-white')
          : 'bg-gray-100 text-gray-600 hover:bg-gray-200'"
      >
        <span 
          v-if="filter.color === 'red'" 
          class="w-1.5 h-1.5 rounded-full"
          :class="activeFilter === filter.key ? 'bg-white' : 'bg-red-500'"
        ></span>
        <span 
          v-else 
          class="w-4 h-4 flex items-center justify-center"
        >
          <svg class="w-3 h-3" fill="none" stroke="currentColor" viewBox="0 0 24 24">
            <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M5 13l4 4L19 7" />
          </svg>
        </span>
        {{ filter.label }}（{{ filter.count }}）
      </button>
      
      <div class="flex-1"></div>
      
      <!-- 评分筛选 -->
      <span class="text-sm text-gray-500">评分≥80</span>
    </div>
  </div>
</template>
