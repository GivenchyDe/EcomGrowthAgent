<template>
  <div class="stepper-card">
    <div class="stepper-track">
      <div class="track-line-bg"></div>
      <div class="track-line-fill" :style="{ width: progressPercent + '%' }"></div>

      <div
        v-for="(step, idx) in steps"
        :key="step.key"
        class="step-node"
        :class="{
          active: currentStep === idx,
          completed: currentStep > idx || (currentStep === 4 && idx === 4)
        }"
      >
        <div class="step-circle">
          <svg
            v-if="currentStep > idx || (currentStep === 4 && idx === 4)"
            width="15"
            height="15"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            stroke-width="3"
          >
            <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <span v-else>{{ idx + 1 }}</span>
        </div>
        <span class="step-label">{{ step.label }}</span>
      </div>
    </div>

    <!-- 当前创作上下文摘要 -->
    <div v-if="currentStep > 0 && (topicDirection || selectedTopic)" class="context-bar">
      <div v-if="topicDirection" class="context-chip">
        <span class="chip-key">主题方向</span>
        <span class="chip-val">{{ topicDirection }}</span>
      </div>
      <div v-if="selectedTopic" class="context-chip highlight">
        <span class="chip-key">已选选题</span>
        <span class="chip-val">{{ selectedTopic }}</span>
      </div>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  currentStep: { type: Number, default: 0 },
  topicDirection: { type: String, default: '' },
  selectedTopic: { type: String, default: '' }
})

const steps = [
  { key: 'topic', label: '输入主题' },
  { key: 'select', label: '选择选题' },
  { key: 'review', label: '审核文章' },
  { key: 'image', label: '生成配图' },
  { key: 'done', label: '完成' }
]

const progressPercent = computed(() => {
  const clamped = Math.max(0, Math.min(4, props.currentStep))
  return (clamped / 4) * 100
})
</script>

<style scoped>
.stepper-card {
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-card);
  padding: 20px 28px;
  box-shadow: var(--shadow-card);
  margin-bottom: 20px;
}

.stepper-track {
  position: relative;
  display: flex;
  justify-content: space-between;
  align-items: flex-start;
}

.track-line-bg,
.track-line-fill {
  position: absolute;
  top: 17px;
  left: 10%;
  height: 2.5px;
  border-radius: 9999px;
}

.track-line-bg {
  width: 80%;
  background: #f0e8e4;
  z-index: 0;
}

.track-line-fill {
  max-width: 80%;
  background: linear-gradient(90deg, #16a34a 0%, #ff2442 100%);
  z-index: 1;
  transition: width 0.35s cubic-bezier(0.22, 1, 0.36, 1);
}

.step-node {
  position: relative;
  z-index: 2;
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 8px;
}

.step-circle {
  width: 36px;
  height: 36px;
  border-radius: 50%;
  background: #ffffff;
  border: 2px solid #e4ddd9;
  color: var(--text-muted);
  font-size: 13px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: all 0.25s ease;
}

.step-node.active .step-circle {
  border-color: var(--brand-primary);
  background: var(--brand-gradient);
  color: #ffffff;
  box-shadow: 0 0 0 5px rgba(255, 36, 66, 0.14);
}

.step-node.completed .step-circle {
  border-color: #16a34a;
  background: #16a34a;
  color: #ffffff;
  box-shadow: none;
}

.step-label {
  font-size: 12.5px;
  font-weight: 500;
  color: var(--text-muted);
  transition: color 0.2s;
}

.step-node.active .step-label {
  color: var(--brand-primary);
  font-weight: 600;
}

.step-node.completed .step-label {
  color: var(--text-primary);
}

.context-bar {
  margin-top: 18px;
  padding-top: 14px;
  border-top: 1px dashed #efe7e3;
  display: flex;
  flex-wrap: wrap;
  gap: 10px;
}

.context-chip {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 5px 12px;
  border-radius: 9999px;
  background: #faf7f5;
  border: 1px solid #ede6e2;
  font-size: 12.5px;
}

.context-chip.highlight {
  background: var(--brand-soft-bg);
  border-color: var(--brand-soft-border);
}

.chip-key {
  color: var(--text-muted);
  font-weight: 500;
}

.chip-val {
  color: var(--text-primary);
  font-weight: 600;
}

.context-chip.highlight .chip-val {
  color: #be123c;
}

@media (max-width: 640px) {
  .stepper-card {
    padding: 16px 14px;
  }

  .step-circle {
    width: 30px;
    height: 30px;
    font-size: 12px;
  }

  .step-label {
    font-size: 11px;
  }
}
</style>
