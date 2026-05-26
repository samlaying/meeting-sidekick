<template>
  <div class="context-header" v-if="summary">
    <span class="context-icon">&#x1f4cd;</span>
    <span class="context-label">讨论：</span>
    <span class="context-text">{{ summary }}</span>
  </div>
</template>

<script setup>
defineProps({
  summary: { type: String, default: '' },
});
</script>

<style scoped>
.context-header {
  padding: 8px 16px;
  background: var(--accent-subtle);
  border-bottom: 1px solid var(--border);
  font-size: 12px;
  display: flex;
  align-items: center;
  gap: 6px;
}

.context-label {
  color: var(--accent);
  font-weight: 600;
}

.context-text {
  color: var(--text-primary);
}
</style>
