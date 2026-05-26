<template>
  <div class="history-view">
    <HistoryList :sessions="session.sessions.value" @select="handleSelect" />
    <div class="history-detail" v-if="session.currentSession.value">
      <h2>{{ session.currentSession.value.title }}</h2>
      <p class="detail-topic">{{ session.currentSession.value.topic }}</p>
    </div>
  </div>
</template>

<script setup>
import { onMounted } from 'vue';
import HistoryList from '@/components/organisms/HistoryList.vue';
import { useSession } from '@/composables/useSession.js';

const session = useSession();

onMounted(() => {
  session.fetchSessions();
});

function handleSelect(sessionId) {
  session.fetchSession(sessionId);
}
</script>

<style scoped>
.history-view {
  max-width: 600px;
  margin: 0 auto;
  padding: 20px;
}

.history-detail {
  margin-top: 20px;
  padding: 16px;
  background: var(--surface);
  border-radius: var(--radius-md);
}

.history-detail h2 {
  font-size: 16px;
  color: var(--text-primary);
}

.detail-topic {
  font-size: 13px;
  color: var(--text-secondary);
  margin-top: 4px;
}
</style>
