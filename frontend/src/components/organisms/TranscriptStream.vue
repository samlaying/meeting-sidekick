<template>
  <div class="transcript-stream">
    <div class="stream-header">
      <span class="stream-title">实时对话</span>
    </div>
    <div class="stream-body" ref="scrollContainer">
      <TranscriptLine
        v-for="seg in segments"
        :key="seg.id"
        :text="seg.text"
        :start-sec="seg.start_sec"
      />
      <div v-if="segments.length === 0" class="stream-empty">
        等待语音输入...
      </div>
    </div>
  </div>
</template>

<script setup>
import { ref, watch, nextTick } from 'vue';
import TranscriptLine from '@/components/molecules/TranscriptLine.vue';

const props = defineProps({
  segments: { type: Array, default: () => [] },
});

const scrollContainer = ref(null);

watch(() => props.segments.length, async () => {
  await nextTick();
  if (scrollContainer.value) {
    scrollContainer.value.scrollTop = scrollContainer.value.scrollHeight;
  }
});
</script>

<style scoped>
.transcript-stream {
  display: flex;
  flex-direction: column;
  height: 100%;
}

.stream-header {
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
}

.stream-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.stream-body {
  flex: 1;
  overflow-y: auto;
  padding: 8px 12px;
}

.stream-empty {
  color: var(--text-muted);
  font-size: 12px;
  text-align: center;
  padding: 20px;
}
</style>
