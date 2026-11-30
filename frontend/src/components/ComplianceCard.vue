<template>
  <div v-if="hasReport" class="compliance-card" :class="riskClass">
    <div class="comp-top">
      <div class="comp-status-group">
        <span class="comp-badge" :class="report.passed ? 'pass' : 'warn'">
          <svg v-if="report.passed" width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.6">
            <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
          <svg v-else width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
            <circle cx="12" cy="12" r="10"/>
            <line x1="12" y1="8" x2="12" y2="12" stroke-linecap="round"/>
            <line x1="12" y1="16" x2="12.01" y2="16" stroke-linecap="round"/>
          </svg>
          <span>{{ report.passed ? '广告法与平台合规通过' : '存在合规风险提示' }}</span>
        </span>
        <span v-if="report.auto_revision_count > 0" class="comp-auto-pill">
          Reflection 自动修正 {{ report.auto_revision_count }} 次
        </span>
      </div>

      <div class="comp-scores">
        <div class="score-item">
          <span class="score-label">综合质量</span>
          <strong class="score-val">{{ report.score ?? '-' }}</strong>
        </div>
        <div class="score-item">
          <span class="score-label">卖点覆盖</span>
          <strong class="score-val">{{ report.selling_point_coverage ?? '-' }}%</strong>
        </div>
        <div class="score-item">
          <span class="score-label">风险等级</span>
          <strong class="score-val" :class="'risk-' + (report.risk_level || 'low')">
            {{ riskText }}
          </strong>
        </div>
      </div>
    </div>

    <div v-if="report.rule_hits && report.rule_hits.length > 0" class="comp-section">
      <div class="comp-sec-title">规则引擎命中项：</div>
      <div class="hit-list">
        <span v-for="(hit, idx) in report.rule_hits" :key="idx" class="hit-tag">
          「{{ hit.word }}」· {{ hit.category_label }}
        </span>
      </div>
    </div>

    <div v-if="report.suggestions && report.suggestions.length > 0" class="comp-section">
      <div class="comp-sec-title">质检优化建议：</div>
      <ul class="sugg-list">
        <li v-for="(s, idx) in report.suggestions" :key="idx">{{ s }}</li>
      </ul>
    </div>
  </div>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  report: { type: Object, default: () => ({}) }
})

const hasReport = computed(() => props.report && Object.keys(props.report).length > 0)

const riskClass = computed(() => `level-${props.report?.risk_level || 'low'}`)

const riskText = computed(() => {
  const map = { low: '低风险', medium: '中风险', high: '高风险' }
  return map[props.report?.risk_level] || '低风险'
})
</script>

<style scoped>
.compliance-card {
  border-radius: 14px;
  padding: 14px 18px;
  margin-bottom: 18px;
  border: 1px solid #bbf7d0;
  background: #f0fdf4;
}

.compliance-card.level-medium {
  border-color: #fde68a;
  background: #fffbeb;
}

.compliance-card.level-high {
  border-color: #fecdd3;
  background: #fff1f2;
}

.comp-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 12px;
}

.comp-status-group {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 8px;
}

.comp-badge {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 13px;
  font-weight: 700;
}

.comp-badge.pass { color: #15803d; }
.comp-badge.warn { color: #be123c; }

.comp-auto-pill {
  font-size: 11.5px;
  font-weight: 600;
  padding: 2px 9px;
  border-radius: 9999px;
  background: #ffffff;
  border: 1px solid #ffd6dc;
  color: #ff2442;
}

.comp-scores {
  display: flex;
  align-items: center;
  gap: 16px;
}

.score-item {
  display: flex;
  align-items: center;
  gap: 6px;
  font-size: 12.5px;
}

.score-label {
  color: #52525b;
}

.score-val {
  font-size: 14px;
  color: #18181b;
}

.risk-low { color: #15803d; }
.risk-medium { color: #b45309; }
.risk-high { color: #be123c; }

.comp-section {
  margin-top: 10px;
  padding-top: 10px;
  border-top: 1px dashed rgba(24, 24, 27, 0.1);
}

.comp-sec-title {
  font-size: 12px;
  font-weight: 600;
  color: #52525b;
  margin-bottom: 6px;
}

.hit-list {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.hit-tag {
  font-size: 12px;
  padding: 2px 9px;
  border-radius: 6px;
  background: #ffffff;
  border: 1px solid #fecdd3;
  color: #be123c;
}

.sugg-list {
  padding-left: 18px;
  font-size: 12.5px;
  color: #3f3f46;
  line-height: 1.6;
}
</style>
