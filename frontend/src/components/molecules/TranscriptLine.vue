<template>
  <div class="transcript-line">
    <span class="transcript-time">{{ formattedTime }}</span>
    <span class="transcript-text">{{ text }}</span>
  </div>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  text: { type: String, required: true },
  startSec: { type: Number, default: 0 },
});

const formattedTime = computed(() => {
  const m = Math.floor(props.startSec / 60);
  const s = Math.floor(props.startSec % 60);
  return `${m}:${s.toString().padStart(2, '0')}`;
});
</script>

<style scoped>
.transcript-line {
  display: flex;
  gap: 10px;
  padding: 6px 0;
  font-size: 13px;
  line-height: 1.5;
  border-bottom: 1px solid var(--border);
}

.transcript-time {
  color: var(--text-muted);
  font-size: 11px;
  flex-shrink: 0;
  padding-top: 2px;
}

.transcript-text {
  color: var(--text-primary);
}
</style>
