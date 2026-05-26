<template>
  <span class="badge" :class="variant">{{ text }}</span>
</template>

<script setup>
defineProps({
  text: { type: String, default: '' },
  variant: { type: String, default: 'default' },
});
</script>

<style scoped>
.badge {
  display: inline-block;
  padding: 2px 8px;
  border-radius: 10px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.03em;
}

.badge.default {
  background: var(--surface);
  color: var(--text-secondary);
}

.badge.accent {
  background: var(--accent-subtle);
  color: var(--accent);
}

.badge.danger {
  background: rgba(239, 68, 68, 0.1);
  color: var(--danger);
}
</style>
