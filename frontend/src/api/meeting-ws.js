import wsClient from './ws-client.js';

export function startMeeting(topic = '') {
  wsClient.send('start_meeting', { payload: { topic } });
}

export function stopMeeting() {
  wsClient.send('stop_meeting');
}

export function sendAudioChunk(base64Audio) {
  console.log(`[WS] Sending audio chunk: ${base64Audio.length} chars`);
  wsClient.send('audio_chunk', { data: base64Audio });
}

export function requestSuggestion() {
  wsClient.send('request_suggestion');
}

export function onTranscript(handler) {
  return wsClient.on('transcript', handler);
}

export function onSuggestion(handler) {
  return wsClient.on('suggestion', handler);
}

export function onStatus(handler) {
  return wsClient.on('status', handler);
}

export function connectMeeting() {
  wsClient.connect();
}

export function disconnectMeeting() {
  wsClient.disconnect();
}
