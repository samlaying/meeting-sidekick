import { ref, computed, onMounted } from 'vue';
import {
  startMeeting as wsStart,
  stopMeeting as wsStop,
  sendAudioChunk,
  requestSuggestion,
  onTranscript,
  onSuggestion,
  onStatus,
  connectMeeting,
  disconnectMeeting,
} from '@/api/meeting-ws.js';
import { useAudioCapture } from './useAudioCapture.js';
import { useTranscript } from './useTranscript.js';
import { useSuggestions } from './useSuggestions.js';

export function useMeeting() {
  const state = ref('idle');
  const topic = ref('');
  const duration = ref(0);
  const latestStatus = ref('');

  // Load available microphones on init
  onMounted(() => {
    loadDevices();
  });

  const transcript = useTranscript();
  const suggestions = useSuggestions();

  const { isCapturing, micLevel, devices, selectedDeviceId, loadDevices, start: startAudio, stop: stopAudio } = useAudioCapture({
    onChunk: (base64) => sendAudioChunk(base64),
    chunkInterval: 5000,
  });

  let durationTimer = null;

  onTranscript((data) => {
    console.log(`[Meeting] Transcript received: ${data.segments?.length} segments`, data.segments?.map(s => s.text));
    transcript.addSegments(data.segments);
  });

  onSuggestion((data) => {
    suggestions.addSuggestion(data);
  });

  onStatus((data) => {
    latestStatus.value = data.message || '';
  });

  async function start(topicText = '') {
    topic.value = topicText;
    transcript.clear();
    suggestions.clear();
    duration.value = 0;

    connectMeeting();
    setTimeout(() => {
      wsStart(topicText);
      startAudio(selectedDeviceId.value);
      state.value = 'recording';

      durationTimer = setInterval(() => {
        duration.value++;
      }, 1000);
    }, 500);
  }

  function stop() {
    wsStop();
    stopAudio();
    state.value = 'idle';
    clearInterval(durationTimer);
  }

  function togglePause() {
    if (state.value === 'recording') {
      stopAudio();
      state.value = 'paused';
    } else if (state.value === 'paused') {
      startAudio();
      state.value = 'recording';
    }
  }

  return {
    state,
    topic,
    duration,
    latestStatus,
    micLevel,
    devices,
    selectedDeviceId,
    loadDevices,
    isRecording: computed(() => state.value === 'recording'),
    isPaused: computed(() => state.value === 'paused'),
    segments: transcript.segments,
    fullText: transcript.fullText,
    suggestions: suggestions.items,
    latestContext: suggestions.latestContext,
    start,
    stop,
    togglePause,
    requestSuggestion: () => requestSuggestion(),
  };
}
