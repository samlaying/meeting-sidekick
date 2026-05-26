import http from './http.js';

export function listSessions(limit = 50, offset = 0) {
  return http.get('/sessions', { params: { limit, offset } });
}

export function getSession(sessionId) {
  return http.get(`/sessions/${sessionId}`);
}

export function deleteSession(sessionId) {
  return http.delete(`/sessions/${sessionId}`);
}
