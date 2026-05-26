<template>
  <div class="project-context-editor" v-if="isVisible">
    <div class="editor-header">
      <span class="editor-title">项目背景</span>
      <BaseButton variant="ghost" size="sm" @click="$emit('close')">
        &#x2715;
      </BaseButton>
    </div>
    <textarea
      v-model="localContext"
      class="editor-textarea"
      placeholder="输入项目背景信息，帮助 AI 给出更精准的建议...&#10;&#10;例如：&#10;- 项目名称：电商App改版&#10;- 当前阶段：需求评审&#10;- 核心目标：提升转化率15%&#10;- 关键约束：Q2必须上线&#10;- 团队成员：前端3人，后端2人，设计1人"
      rows="8"
    />
    <div class="editor-actions">
      <BaseButton variant="ghost" size="sm" @click="handleClear">
        清除
      </BaseButton>
      <BaseButton variant="primary" size="sm" @click="handleSave">
        保存
      </BaseButton>
    </div>
  </div>
</template>

<script setup>
import { ref, watch } from 'vue';
import BaseButton from '@/components/atoms/BaseButton.vue';
import http from '@/api/http.js';

const props = defineProps({
  isVisible: { type: Boolean, default: false },
  initialContext: { type: String, default: '' },
});

const emit = defineEmits(['close', 'saved']);

const localContext = ref(props.initialContext);

watch(() => props.initialContext, (newVal) => {
  localContext.value = newVal;
});

async function handleSave() {
  try {
    await http.put('/project/context', { context: localContext.value });
    emit('saved', localContext.value);
    emit('close');
  } catch (err) {
    console.error('Failed to save project context:', err);
  }
}

async function handleClear() {
  localContext.value = '';
  try {
    await http.delete('/project/context');
    emit('saved', '');
  } catch (err) {
    console.error('Failed to clear project context:', err);
  }
}
</script>

<style scoped>
.project-context-editor {
  position: absolute;
  top: 100%;
  left: 0;
  right: 0;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius-md);
  margin-top: 8px;
  padding: 12px;
  z-index: 100;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.4);
}

.editor-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 8px;
}

.editor-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-secondary);
  text-transform: uppercase;
  letter-spacing: 0.05em;
}

.editor-textarea {
  width: 100%;
  background: var(--bg);
  border: 1px solid var(--border);
  border-radius: var(--radius-sm);
  color: var(--text-primary);
  font-family: var(--font-body);
  font-size: 12px;
  line-height: 1.5;
  padding: 8px;
  resize: vertical;
  min-height: 120px;
}

.editor-textarea:focus {
  outline: none;
  border-color: var(--accent);
}

.editor-textarea::placeholder {
  color: var(--text-muted);
}

.editor-actions {
  display: flex;
  justify-content: flex-end;
  gap: 8px;
  margin-top: 8px;
}
</style>
