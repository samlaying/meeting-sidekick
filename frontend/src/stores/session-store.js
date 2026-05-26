import { defineStore } from 'pinia';
import { useSession } from '@/composables/useSession.js';

export const useSessionStore = defineStore('session', () => {
  const session = useSession();

  return {
    sessions: session.sessions,
    currentSession: session.currentSession,
    loading: session.loading,
    fetchSessions: session.fetchSessions,
    fetchSession: session.fetchSession,
    removeSession: session.removeSession,
  };
});
