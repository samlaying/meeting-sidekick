<template>
  <div class="history-list">
    <div class="history-header">
      <span>历史记录</span>
    </div>
    <div v-for="s in sessions" :key="s.id" class="history-item" @click="$emit('select', s.id)">
      <div class="history-title">{{ s.title }}</div>
      <div class="history-meta">{{ formatTime(s.started_at) }} · {{ s.status }}</div>
    </div>
    <div v-if="sessions.length === 0" class="history-empty">暂无历史记录</div>
  </div>
</template>

<script setup>
defineProps({
  sessions: { type: Array, default: () => [] },
});

defineEmits(['select']);

function formatTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return `${d.getFullYear()}-${(d.getMonth() + 1).toString().padStart(2, '0')}-${d.getDate().toString().padStart(2, '0')}`;
}
</script>

<style scoped>
.history-list {
  padding: 12px;
}

.history-header {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  padding: 8px 0;
  border-bottom: 1px solid var(--border);
  margin-bottom: 8px;
}

.history-item {
  padding: 10px 12px;
  border-radius: var(--radius-sm);
  cursor: pointer;
  transition: background 0.2s;
}

.history-item:hover {
  background: var(--surface-hover);
}

.history-title {
  font-size: 13px;
  color: var(--text-primary);
}

.history-meta {
  font-size: 11px;
  color: var(--text-muted);
  margin-top: 2px;
}

.history-empty {
  text-align: center;
  color: var(--text-muted);
  font-size: 12px;
  padding: 20px;
}
</style>
