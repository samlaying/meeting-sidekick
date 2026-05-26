<template>
  <div class="suggestion-card" :style="{ '--type-color': typeColor }">
    <span class="suggestion-type">{{ type }}</span>
    <p class="suggestion-text">{{ text }}</p>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  type: { type: String, required: true },
  text: { type: String, required: true },
});

const typeColor = computed(() => {
  const map = { '追问': '#f59e0b', '补充': '#3b82f6', '表态': '#10b981' };
  return map[props.type] || '#888';
});
</script>

<style scoped>
.suggestion-card {
  background: var(--surface);
  border-radius: 8px;
  padding: 12px 14px;
  border-left: 3px solid var(--type-color);
  margin-bottom: 10px;
  transition: transform 0.2s ease;
}

.suggestion-card:hover {
  transform: translateX(2px);
}

.suggestion-type {
  font-size: 11px;
  font-weight: 700;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: var(--type-color);
}

.suggestion-text {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-primary);
  margin: 4px 0 0;
}
</style>
