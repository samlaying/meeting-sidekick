import { defineStore } from 'pinia';
import { useMeeting } from '@/composables/useMeeting.js';

export const useMeetingStore = defineStore('meeting', () => {
  const meeting = useMeeting();

  return {
    state: meeting.state,
    topic: meeting.topic,
    duration: meeting.duration,
    micLevel: meeting.micLevel,
    devices: meeting.devices,
    selectedDeviceId: meeting.selectedDeviceId,
    loadDevices: meeting.loadDevices,
    segments: meeting.segments,
    suggestions: meeting.suggestions,
    latestContext: meeting.latestContext,
    isRecording: meeting.isRecording,
    isPaused: meeting.isPaused,
    start: meeting.start,
    stop: meeting.stop,
    togglePause: meeting.togglePause,
    requestSuggestion: meeting.requestSuggestion,
  };
});
