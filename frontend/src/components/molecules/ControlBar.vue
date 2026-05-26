<template>
  <div class="control-bar">
    <div class="control-left">
      <PulseDot :active="state === 'recording'" />
      <span class="control-state" v-if="state === 'recording'">录音中</span>
      <span class="control-state" v-else-if="state === 'paused'">已暂停</span>
      <span class="control-state" v-else>就绪</span>
      <MeetingTimer :seconds="duration" />
    </div>
    <div class="control-right">
      <BaseButton v-if="state === 'idle'" variant="primary" size="sm" @click="$emit('start')">
        &#9654; 开始
      </BaseButton>
      <template v-else>
        <BaseButton variant="ghost" size="sm" @click="$emit('pause')">
          {{ state === 'paused' ? '&#9654; 继续' : '&#9208; 暂停' }}
        </BaseButton>
        <BaseButton variant="danger" size="sm" @click="$emit('stop')">
          &#9632; 结束
        </BaseButton>
        <BaseButton variant="ghost" size="sm" @click="$emit('request-suggestion')">
          &#x1f4a1; 建议
        </BaseButton>
      </template>
    </div>
  </div>
</template>

<script setup>
import PulseDot from '@/components/atoms/PulseDot.vue';
import MeetingTimer from '@/components/molecules/MeetingTimer.vue';
import BaseButton from '@/components/atoms/BaseButton.vue';

defineProps({
  state: { type: String, default: 'idle' },
  duration: { type: Number, default: 0 },
});

defineEmits(['start', 'stop', 'pause', 'request-suggestion']);
</script>

<style scoped>
.control-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-top: 1px solid var(--border);
  background: var(--surface);
}

.control-left {
  display: flex;
  align-items: center;
  gap: 8px;
}

.control-state {
  font-size: 12px;
  color: var(--text-secondary);
}

.control-right {
  display: flex;
  align-items: center;
  gap: 6px;
}
</style>
