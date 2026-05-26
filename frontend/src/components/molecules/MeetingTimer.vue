<template>
  <span class="meeting-timer">{{ formatted }}</span>
</template>

<script setup>
import { computed } from 'vue';

const props = defineProps({
  seconds: { type: Number, default: 0 },
});

const formatted = computed(() => {
  const m = Math.floor(props.seconds / 60);
  const s = props.seconds % 60;
  return `${m.toString().padStart(2, '0')}:${s.toString().padStart(2, '0')}`;
});
</script>

<style scoped>
.meeting-timer {
  font-variant-numeric: tabular-nums;
  font-size: 13px;
  color: var(--text-secondary);
}
</style>
