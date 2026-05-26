<template>
  <div class="suggestion-list">
    <div v-if="suggestions.length === 0" class="suggestion-empty">
      <p>开始录音后，AI 建议将出现在这里</p>
    </div>
    <div v-for="(s, i) in latestSuggestions" :key="i">
      <SuggestionCard :type="s.type" :text="s.text" />
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue';
import SuggestionCard from '@/components/molecules/SuggestionCard.vue';

const props = defineProps({
  suggestions: { type: Array, default: () => [] },
});

const latestSuggestions = computed(() => {
  if (props.suggestions.length === 0) return [];
  return props.suggestions[props.suggestions.length - 1].suggestions || [];
});
</script>

<style scoped>
.suggestion-list {
  padding: 4px 0;
}

.suggestion-empty {
  text-align: center;
  padding: 40px 20px;
  color: var(--text-muted);
  font-size: 13px;
}
</style>
