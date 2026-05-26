import { ref, computed } from 'vue';

export function useTranscript() {
  const segments = ref([]);
  const fullText = computed(() =>
    segments.value.map((s) => s.text).join(' ')
  );

  function addSegments(newSegments) {
    segments.value.push(...newSegments);
  }

  function clear() {
    segments.value = [];
  }

  return { segments, fullText, addSegments, clear };
}
