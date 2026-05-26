import { ref, onUnmounted } from 'vue';

export function useAudioCapture({ onChunk, chunkInterval = 5000 } = {}) {
  const isCapturing = ref(false);
  const error = ref(null);
  const micLevel = ref(0);
  const devices = ref([]);
  const selectedDeviceId = ref('');

  let mediaRecorder = null;
  let chunks = [];
  let audioContext = null;
  let analyser = null;
  let animFrame = null;

  function startLevelMonitor(stream) {
    try {
      audioContext = new (window.AudioContext || window.webkitAudioContext)();
      const source = audioContext.createMediaStreamSource(stream);
      analyser = audioContext.createAnalyser();
      analyser.fftSize = 256;
      source.connect(analyser);

      const dataArray = new Uint8Array(analyser.frequencyBinCount);
      function update() {
        if (!analyser) return;
        analyser.getByteFrequencyData(dataArray);
        const avg = dataArray.reduce((a, b) => a + b, 0) / dataArray.length;
        micLevel.value = Math.round(avg);
        animFrame = requestAnimationFrame(update);
      }
      update();
    } catch (e) {
      console.warn('[AudioCapture] Could not start level monitor:', e);
    }
  }

  function stopLevelMonitor() {
    if (animFrame) cancelAnimationFrame(animFrame);
    if (audioContext) { audioContext.close(); audioContext = null; }
    analyser = null;
    micLevel.value = 0;
  }

  async function loadDevices() {
    try {
      // Request a temporary stream to get permission, then enumerate
      const tempStream = await navigator.mediaDevices.getUserMedia({ audio: true });
      tempStream.getTracks().forEach(t => t.stop());

      const allDevices = await navigator.mediaDevices.enumerateDevices();
      devices.value = allDevices.filter(d => d.kind === 'audioinput');
      console.log('[AudioCapture] Available mics:', devices.value.map(d => d.label));

      // Default to first non-BlackHole device, or first device
      if (!selectedDeviceId.value && devices.value.length > 0) {
        const realMic = devices.value.find(d => !d.label.toLowerCase().includes('blackhole'));
        selectedDeviceId.value = realMic ? realMic.deviceId : devices.value[0].deviceId;
      }
    } catch (e) {
      console.error('[AudioCapture] Failed to enumerate devices:', e);
    }
  }

  async function start(deviceId) {
    try {
      const targetDeviceId = deviceId || selectedDeviceId.value;
      const constraints = {
        audio: {
          echoCancellation: false,
          noiseSuppression: false,
          autoGainControl: false,
        },
      };
      if (targetDeviceId) {
        constraints.audio.deviceId = { exact: targetDeviceId };
      }

      const stream = await navigator.mediaDevices.getUserMedia(constraints);

      const track = stream.getAudioTracks()[0];
      const settings = track.getSettings();
      console.log('[AudioCapture] Using device:', track.label);
      console.log('[AudioCapture] Settings:', JSON.stringify(settings));
      startLevelMonitor(stream);

      mediaRecorder = new MediaRecorder(stream, {
        mimeType: 'audio/webm;codecs=opus',
      });

      mediaRecorder.ondataavailable = async (e) => {
        if (e.data.size > 0) {
          chunks.push(e.data);
        }
      };

      mediaRecorder.onstop = async () => {
        const blob = new Blob(chunks, { type: 'audio/webm' });
        chunks = [];

        console.log(`[AudioCapture] Chunk: ${blob.size} bytes, level: ${micLevel.value}`);

        const reader = new FileReader();
        reader.onloadend = () => {
          const base64 = reader.result.split(',')[1];
          onChunk?.(base64);
        };
        reader.readAsDataURL(blob);

        if (isCapturing.value && mediaRecorder?.state !== 'recording') {
          mediaRecorder.start();
          scheduleStop();
        }
      };

      mediaRecorder.start();
      isCapturing.value = true;
      scheduleStop();
    } catch (err) {
      error.value = err.message;
      console.error('[AudioCapture] Error:', err);
    }
  }

  function scheduleStop() {
    setTimeout(() => {
      if (mediaRecorder?.state === 'recording') {
        mediaRecorder.stop();
      }
    }, chunkInterval);
  }

  function stop() {
    isCapturing.value = false;
    stopLevelMonitor();
    if (mediaRecorder?.state === 'recording') {
      mediaRecorder.stop();
    }
    mediaRecorder?.stream.getTracks().forEach((t) => t.stop());
    mediaRecorder = null;
    chunks = [];
  }

  onUnmounted(stop);

  return {
    isCapturing, error, micLevel,
    devices, selectedDeviceId,
    loadDevices, start, stop,
  };
}
