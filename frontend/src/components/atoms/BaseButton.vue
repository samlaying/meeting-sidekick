<template>
  <button class="btn" :class="[variant, size]" @click="$emit('click')">
    <slot />
  </button>
</template>

<script setup>
defineProps({
  variant: { type: String, default: 'default' },
  size: { type: String, default: 'md' },
});

defineEmits(['click']);
</script>

<style scoped>
.btn {
  border-radius: var(--radius-sm);
  font-weight: 500;
  transition: all 0.2s;
  display: inline-flex;
  align-items: center;
  gap: 6px;
}

.btn.default {
  background: var(--surface);
  color: var(--text-primary);
  border: 1px solid var(--border);
}
.btn.default:hover {
  background: var(--surface-hover);
}

.btn.primary {
  background: var(--accent);
  color: #000;
}
.btn.primary:hover {
  opacity: 0.9;
}

.btn.ghost {
  background: transparent;
  color: var(--text-secondary);
}
.btn.ghost:hover {
  background: var(--surface-hover);
}

.btn.danger {
  background: var(--danger);
  color: #fff;
}

.btn.sm {
  padding: 4px 10px;
  font-size: 12px;
}

.btn.md {
  padding: 8px 16px;
  font-size: 13px;
}
</style>
