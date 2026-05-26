<template>
  <div class="floating-panel" :class="{ expanded: isExpanded }">
    <header class="panel-header">
      <span class="header-title">&#x26A1; MeetingSidekick</span>
      <div class="header-actions">
        <select
          v-if="devices.length > 0"
          class="mic-select"
          :value="selectedDeviceId"
          @change="emit('change-device', $event.target.value)"
          title="选择麦克风"
        >
          <option v-for="d in devices" :key="d.deviceId" :value="d.deviceId">
            {{ d.label || `麦克风 ${devices.indexOf(d) + 1}` }}
          </option>
        </select>
        <BaseButton variant="ghost" size="sm" @click="showProjectContext = !showProjectContext" title="项目背景">
          &#x1f4cb;
        </BaseButton>
        <BaseButton variant="ghost" size="sm" @click="$emit('toggle-expand')">
          {{ isExpanded ? '&#8863;' : '&#8862;' }}
        </BaseButton>
      </div>
      <ProjectContextEditor
        :is-visible="showProjectContext"
        :initial-context="projectContext"
        @close="showProjectContext = false"
        @saved="handleProjectContextSaved"
      />
    </header>

    <ContextHeader v-if="latestContext" :summary="latestContext" />

    <div class="panel-body" v-if="!isExpanded">
      <div class="compact-transcript">
        <div class="compact-transcript-header">
          <span>实时对话</span>
          <span v-if="state === 'recording'" class="mic-indicator">
            <span class="mic-dot" :class="{ active: micLevel > 5 }"></span>
            {{ micLevel > 5 ? '检测到声音' : '静音' }}
          </span>
        </div>
        <div class="compact-transcript-content" ref="transcriptScroll">
          <div v-if="segments.length === 0" class="compact-empty">
            {{ state === 'recording' ? '正在聆听...' : '点击开始录音' }}
          </div>
          <div v-for="seg in segments" :key="seg.id" class="compact-segment">
            {{ seg.text }}
          </div>
        </div>
      </div>
      <SuggestionList :suggestions="suggestions" />
    </div>

    <div class="panel-body-expanded" v-else>
      <div class="expanded-left">
        <SessionSidebar :sessions="historySessions" @select="$emit('select-session', $event)" />
      </div>
      <div class="expanded-center">
        <TranscriptStream :segments="segments" />
      </div>
      <div class="expanded-right">
        <SuggestionList :suggestions="suggestions" />
      </div>
    </div>

    <ControlBar
      :state="state"
      :duration="duration"
      @start="$emit('start')"
      @stop="$emit('stop')"
      @pause="$emit('pause')"
      @request-suggestion="$emit('request-suggestion')"
    />
  </div>
</template>

<script setup>
import { ref, watch, nextTick, onMounted } from 'vue';
import BaseButton from '@/components/atoms/BaseButton.vue';
import ContextHeader from '@/components/molecules/ContextHeader.vue';
import ProjectContextEditor from '@/components/molecules/ProjectContextEditor.vue';
import SuggestionList from '@/components/organisms/SuggestionList.vue';
import TranscriptStream from '@/components/organisms/TranscriptStream.vue';
import SessionSidebar from '@/components/organisms/SessionSidebar.vue';
import ControlBar from '@/components/molecules/ControlBar.vue';
import http from '@/api/http.js';

const props = defineProps({
  state: { type: String, default: 'idle' },
  duration: { type: Number, default: 0 },
  micLevel: { type: Number, default: 0 },
  devices: { type: Array, default: () => [] },
  selectedDeviceId: { type: String, default: '' },
  suggestions: { type: Array, default: () => [] },
  latestContext: { type: String, default: '' },
  isExpanded: { type: Boolean, default: false },
  segments: { type: Array, default: () => [] },
  historySessions: { type: Array, default: () => [] },
});

const emit = defineEmits(['start', 'stop', 'pause', 'request-suggestion', 'toggle-expand', 'select-session', 'change-device']);

const transcriptScroll = ref(null);
const showProjectContext = ref(false);
const projectContext = ref('');

// 加载项目上下文
onMounted(async () => {
  try {
    const { data } = await http.get('/project/context');
    projectContext.value = data.context || '';
  } catch (err) {
    console.error('Failed to load project context:', err);
  }
});

function handleProjectContextSaved(newContext) {
  projectContext.value = newContext;
}

watch(() => props.segments.length, async () => {
  await nextTick();
  if (transcriptScroll.value) {
    transcriptScroll.value.scrollTop = transcriptScroll.value.scrollHeight;
  }
});
</script>

<style scoped>
.floating-panel {
  width: 360px;
  height: 520px;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: 12px;
  display: flex;
  flex-direction: column;
  overflow: hidden;
  box-shadow: 0 8px 32px rgba(0, 0, 0, 0.5);
  font-family: var(--font-body);
  transition: width 0.3s ease, height 0.3s ease;
}

.floating-panel.expanded {
  width: 880px;
  height: 580px;
}

.panel-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 10px 16px;
  border-bottom: 1px solid var(--border);
  background: var(--surface);
  position: relative;
}

.header-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--text-secondary);
  letter-spacing: 0.02em;
}

.header-actions {
  display: flex;
  gap: 4px;
  align-items: center;
}

.mic-select {
  font-size: 11px;
  background: var(--bg);
  color: var(--text-secondary);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  padding: 2px 4px;
  max-width: 140px;
  cursor: pointer;
  outline: none;
}

.mic-select:focus {
  border-color: var(--accent);
}

.panel-body {
  flex: 1;
  overflow-y: auto;
  padding: 12px;
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.compact-transcript {
  background: var(--surface);
  border-radius: var(--radius-md);
  border: 1px solid var(--border);
  max-height: 180px;
  display: flex;
  flex-direction: column;
}

.compact-transcript-header {
  font-size: 11px;
  font-weight: 600;
  color: var(--text-muted);
  text-transform: uppercase;
  letter-spacing: 0.05em;
  padding: 8px 12px;
  border-bottom: 1px solid var(--border);
  display: flex;
  justify-content: space-between;
  align-items: center;
}

.mic-indicator {
  display: flex;
  align-items: center;
  gap: 4px;
  font-size: 10px;
  text-transform: none;
  letter-spacing: normal;
}

.mic-dot {
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--text-muted);
  transition: background 0.15s;
}

.mic-dot.active {
  background: #4ade80;
  box-shadow: 0 0 6px rgba(74, 222, 128, 0.5);
}

.compact-transcript-content {
  flex: 1;
  overflow-y: auto;
  padding: 8px 12px;
}

.compact-segment {
  font-size: 13px;
  line-height: 1.6;
  color: var(--text-primary);
  padding: 4px 0;
  border-bottom: 1px solid var(--border);
}

.compact-segment:last-child {
  border-bottom: none;
}

.compact-empty {
  font-size: 12px;
  color: var(--text-muted);
  text-align: center;
  padding: 16px;
}

.panel-body-expanded {
  flex: 1;
  display: flex;
  overflow: hidden;
}

.expanded-left {
  flex-shrink: 0;
}

.expanded-center {
  flex: 1;
  border-right: 1px solid var(--border);
}

.expanded-right {
  width: 260px;
  flex-shrink: 0;
  overflow-y: auto;
  padding: 12px;
}
</style>
