import { ref, computed } from 'vue';

export function useSuggestions() {
  const items = ref([]);
  const latestContext = computed(() =>
    items.value.length > 0 ? items.value[items.value.length - 1].context_summary : ''
  );

  function addSuggestion(result) {
    items.value.push(result);
  }

  function clear() {
    items.value = [];
  }

  return { items, latestContext, addSuggestion, clear };
}
