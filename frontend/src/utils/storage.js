const PREFIX = 'ms_';

export function getStorage(key, defaultValue = null) {
  try {
    const raw = localStorage.getItem(PREFIX + key);
    return raw ? JSON.parse(raw) : defaultValue;
  } catch {
    return defaultValue;
  }
}

export function setStorage(key, value) {
  localStorage.setItem(PREFIX + key, JSON.stringify(value));
}

export function removeStorage(key) {
  localStorage.removeItem(PREFIX + key);
}
