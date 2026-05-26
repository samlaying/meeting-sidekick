import { ref } from 'vue';
import { listSessions, getSession, deleteSession } from '@/api/session-api.js';

export function useSession() {
  const sessions = ref([]);
  const currentSession = ref(null);
  const loading = ref(false);

  async function fetchSessions(limit = 50, offset = 0) {
    loading.value = true;
    try {
      const { data } = await listSessions(limit, offset);
      sessions.value = data.sessions;
    } finally {
      loading.value = false;
    }
  }

  async function fetchSession(sessionId) {
    const { data } = await getSession(sessionId);
    currentSession.value = data;
  }

  async function removeSession(sessionId) {
    await deleteSession(sessionId);
    sessions.value = sessions.value.filter((s) => s.id !== sessionId);
  }

  return { sessions, currentSession, loading, fetchSessions, fetchSession, removeSession };
}
