<template>
  <div class="meeting-view">
    <FloatingPanel
      :state="meeting.state.value"
      :duration="meeting.duration.value"
      :mic-level="meeting.micLevel.value"
      :devices="meeting.devices.value"
      :selected-device-id="meeting.selectedDeviceId.value"
      :suggestions="meeting.suggestions.value"
      :latest-context="meeting.latestContext.value"
      :is-expanded="isExpanded"
      :segments="meeting.segments.value"
      :history-sessions="session.sessions.value"
      @start="handleStart"
      @stop="meeting.stop()"
      @pause="meeting.togglePause()"
      @request-suggestion="meeting.requestSuggestion()"
      @toggle-expand="isExpanded = !isExpanded"
      @select-session="handleSelectSession"
      @change-device="handleChangeDevice"
    />
  </div>
</template>

<script setup>
import { ref, onMounted } from 'vue';
import FloatingPanel from '@/components/organisms/FloatingPanel.vue';
import { useMeeting } from '@/composables/useMeeting.js';
import { useSession } from '@/composables/useSession.js';

const meeting = useMeeting();
const session = useSession();
const isExpanded = ref(false);

onMounted(() => {
  session.fetchSessions();
});

function handleStart() {
  meeting.start();
}

function handleSelectSession(sessionId) {
  session.fetchSession(sessionId);
}

function handleChangeDevice(deviceId) {
  meeting.selectedDeviceId.value = deviceId;
}
</script>

<style scoped>
.meeting-view {
  display: flex;
  justify-content: center;
  align-items: center;
  height: 100vh;
}
</style>
