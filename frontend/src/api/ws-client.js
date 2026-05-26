class WSClient {
  constructor(url) {
    this._url = url;
    this._ws = null;
    this._listeners = new Map();
    this._reconnectTimer = null;
    this._reconnectDelay = 1000;
  }

  connect() {
    this._ws = new WebSocket(this._url);

    this._ws.onopen = () => {
      this._emit('_connected');
      this._reconnectDelay = 1000;
    };

    this._ws.onmessage = (event) => {
      try {
        const data = JSON.parse(event.data);
        console.log(`[WS] Received: ${data.type}`, data.payload?.segments?.length ? `${data.payload.segments.length} segments` : '');
        this._emit(data.type, data.payload);
        this._emit('_message', data);
      } catch (e) {
        console.error('WS parse error:', e);
      }
    };

    this._ws.onclose = () => {
      this._emit('_disconnected');
      this._scheduleReconnect();
    };

    this._ws.onerror = (err) => {
      this._emit('_error', err);
    };
  }

  send(type, payload = {}) {
    if (this._ws?.readyState === WebSocket.OPEN) {
      this._ws.send(JSON.stringify({ type, ...payload }));
    }
  }

  on(event, handler) {
    if (!this._listeners.has(event)) {
      this._listeners.set(event, []);
    }
    this._listeners.get(event).push(handler);
    return () => this.off(event, handler);
  }

  off(event, handler) {
    const list = this._listeners.get(event);
    if (list) {
      const idx = list.indexOf(handler);
      if (idx !== -1) list.splice(idx, 1);
    }
  }

  disconnect() {
    clearTimeout(this._reconnectTimer);
    this._ws?.close();
  }

  _emit(event, data) {
    (this._listeners.get(event) || []).forEach((fn) => fn(data));
  }

  _scheduleReconnect() {
    this._reconnectTimer = setTimeout(() => {
      this._reconnectDelay = Math.min(this._reconnectDelay * 2, 10000);
      this.connect();
    }, this._reconnectDelay);
  }
}

const wsClient = new WSClient(
  `ws://${window.location.hostname}:1234/ws/meeting`
);

export default wsClient;
