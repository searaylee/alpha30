<script setup>
import { computed } from 'vue'
import { useAppStore } from '@/stores/app'

const store = useAppStore()

const sectors = computed(() => store.hotSectors || [])
</script>

<template>
  <div class="card p-4">
    <div class="flex items-center gap-2 mb-3">
      <svg class="w-5 h-5 text-orange-500" fill="none" stroke="currentColor" viewBox="0 0 24 24">
        <path stroke-linecap="round" stroke-linejoin="round" stroke-width="2" d="M17.657 18.657A8 8 0 016.343 7.343S7 9 9 10c0-2 .5-5 2.986-7C14 5 16.09 5.777 17.656 7.343A7.975 7.975 0 0120 13a7.975 7.975 0 01-2.343 5.657z" />
      </svg>
      <span class="font-medium text-gray-700">热点板块</span>
    </div>
    
    <div class="flex flex-wrap gap-2">
      <span 
        v-for="(sector, index) in sectors" 
        :key="index"
        class="inline-flex items-center gap-1 px-3 py-1.5 bg-gray-50 rounded-full text-sm"
      >
        <span class="text-gray-700">{{ sector.name }}</span>
        <span 
          class="font-medium"
          :class="sector.change_pct >= 0 ? 'text-red-500' : 'text-green-500'"
        >
          {{ sector.change_pct >= 0 ? '+' : '' }}{{ sector.change_pct.toFixed(2) }}%
        </span>
      </span>
      
      <span v-if="sectors.length === 0" class="text-gray-400 text-sm">
        暂无数据
      </span>
    </div>
  </div>
</template>
