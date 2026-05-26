<template>
  <div class="session-sidebar">
    <div class="sidebar-header">
      <span class="sidebar-title">SESSIONS</span>
    </div>
    <div class="sidebar-list">
      <div
        v-for="s in sessions"
        :key="s.id"
        class="session-item"
        :class="{ active: s.id === activeId }"
        @click="$emit('select', s.id)"
      >
        <span class="session-status-dot" :class="s.status" />
        <div class="session-info">
          <span class="session-title">{{ s.title }}</span>
          <span class="session-meta">{{ formatTime(s.started_at) }}</span>
        </div>
      </div>
      <div v-if="sessions.length === 0" class="sidebar-empty">
        暂无会话记录
      </div>
    </div>
  </div>
</template>

<script setup>
defineProps({
  sessions: { type: Array, default: () => [] },
  activeId: { type: String, default: '' },
});

defineEmits(['select']);

function formatTime(iso) {
  if (!iso) return '';
  const d = new Date(iso);
  return `${(d.getMonth() + 1).toString().padStart(2, '0')}-${d.getDate().toString().padStart(2, '0')} ${d.getHours()}:${d.getMinutes().toString().padStart(2, '0')}`;
}
</script>

<style scoped>
.session-sidebar {
  width: 200px;
  border-right: 1px solid var(--border);
  display: flex;
  flex-direction: column;
  background: var(--surface);
}

.sidebar-header {
  padding: 12px 16px;
  border-bottom: 1px solid var(--border);
}

.sidebar-title {
  font-size: 11px;
  font-weight: 700;
  color: var(--text-muted);
  letter-spacing: 0.1em;
}

.sidebar-list {
  flex: 1;
  overflow-y: auto;
}

.session-item {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 16px;
  cursor: pointer;
  border-bottom: 1px solid var(--border);
  transition: background 0.2s;
}

.session-item:hover {
  background: var(--surface-hover);
}

.session-item.active {
  background: var(--accent-subtle);
}

.session-status-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  flex-shrink: 0;
}

.session-status-dot.active {
  background: var(--success);
}

.session-status-dot.stopped {
  background: var(--text-muted);
}

.session-info {
  display: flex;
  flex-direction: column;
  gap: 2px;
  min-width: 0;
}

.session-title {
  font-size: 12px;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.session-meta {
  font-size: 10px;
  color: var(--text-muted);
}

.sidebar-empty {
  padding: 20px;
  text-align: center;
  color: var(--text-muted);
  font-size: 12px;
}
</style>
