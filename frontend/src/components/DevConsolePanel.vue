<template>
  <section class="dev-console" :class="{ open }">
    <div class="console-header" @click="$emit('update:open', !open)">
      <div class="console-title-group">
        <span class="console-icon" aria-hidden="true">
          <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <polyline points="4 17 10 11 4 5" stroke-linecap="round" stroke-linejoin="round"/>
            <line x1="12" y1="19" x2="20" y2="19" stroke-linecap="round"/>
          </svg>
        </span>
        <span class="console-title">执行指标与流式日志</span>
        <span v-if="nodeMetrics.length > 0" class="console-pill">
          {{ totalDuration }} · {{ totalTokens.toLocaleString() }} tokens
        </span>
        <span v-if="streamLogs.length > 0" class="console-pill accent">
          {{ streamLogs.length }} 事件
        </span>
      </div>

      <div class="console-right">
        <span class="expand-hint">{{ open ? '收起' : '展开详情' }}</span>
        <svg
          class="chevron"
          :class="{ rotated: open }"
          width="16"
          height="16"
          viewBox="0 0 24 24"
          fill="none"
          stroke="currentColor"
          stroke-width="2"
        >
          <path d="M6 9l6 6 6-6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </div>
    </div>

    <div v-if="open" class="console-body">
      <!-- 顶部 Tab 切换与操作 -->
      <div class="console-tabs-bar">
        <div class="console-tabs">
          <button
            type="button"
            class="c-tab"
            :class="{ active: activeTab === 'metrics' }"
            @click="$emit('update:activeTab', 'metrics')"
          >
            节点指标 ({{ nodeMetrics.length }})
          </button>
          <button
            type="button"
            class="c-tab"
            :class="{ active: activeTab === 'logs' }"
            @click="$emit('update:activeTab', 'logs')"
          >
            Graph 流式日志 ({{ streamLogs.length }})
          </button>
        </div>

        <button
          v-if="activeTab === 'logs' && streamLogs.length > 0"
          type="button"
          class="clear-btn"
          @click="$emit('clear-logs')"
        >
          清空日志
        </button>
      </div>

      <!-- Tab 1: 节点指标 + 调试信息 -->
      <div v-if="activeTab === 'metrics'" class="tab-panel">
        <div v-if="nodeMetrics.length === 0" class="empty-tip">
          暂无节点执行指标，启动工作流后将自动记录耗时与 Token 消耗。
        </div>

        <template v-else>
          <div class="summary-grid">
            <div class="summary-box">
              <div class="summary-val">{{ totalDuration }}</div>
              <div class="summary-label">总耗时</div>
            </div>
            <div class="summary-box">
              <div class="summary-val">{{ totalTokens.toLocaleString() }}</div>
              <div class="summary-label">总 Token</div>
            </div>
            <div class="summary-box">
              <div class="summary-val">{{ nodeMetrics.length }}</div>
              <div class="summary-label">已执行节点</div>
            </div>
          </div>

          <div class="metrics-rows">
            <div v-for="(metric, idx) in nodeMetrics" :key="idx" class="metric-row">
              <div class="metric-name">{{ getNodeDisplayName(metric.node_name) }}</div>
              <div class="metric-kv">
                <span>耗时 <strong>{{ formatDuration(metric.duration_ms) }}</strong></span>
                <span>输入 <strong>{{ metric.input_tokens || 0 }}</strong></span>
                <span>输出 <strong>{{ metric.output_tokens || 0 }}</strong></span>
                <span>总计 <strong class="accent">{{ metric.total_tokens || 0 }}</strong></span>
                <span v-if="metric.model" class="model-tag">{{ metric.model }}</span>
              </div>
            </div>
          </div>
        </template>

        <div v-if="threadId" class="debug-strip">
          <span><strong>Thread ID:</strong> {{ threadId }}</span>
          <span v-if="workflowStatus"><strong>状态:</strong> {{ workflowStatus }}</span>
        </div>
      </div>

      <!-- Tab 2: Graph 流式日志 -->
      <div v-else class="tab-panel">
        <div v-if="streamLogs.length === 0" class="empty-tip">
          暂无流式日志，执行选题、写作或审稿操作时将实时记录事件流。
        </div>

        <template v-else>
          <div class="log-terminal" ref="logListRef">
            <div
              v-for="(log, idx) in streamLogs"
              :key="idx"
              class="log-line"
              :class="'log-type-' + log.type"
            >
              <div class="log-meta">
                <span class="log-time">{{ log.time }}</span>
                <span class="log-badge" :class="'badge-' + log.type">{{ log.type }}</span>
                <span v-if="log.source" class="log-src">{{ log.source }}</span>
              </div>
              <div class="log-msg">
                <span v-if="log.type === 'llm_token'" class="log-token">{{ log.content }}</span>
                <template v-else>
                  <span>{{ log.message }}</span>
                  <pre v-if="log.data" class="log-json">{{ formatLogData(log.data) }}</pre>
                </template>
              </div>
            </div>
          </div>

          <div class="log-stats">
            <span>总事件: <strong>{{ streamLogs.length }}</strong></span>
            <span>Token 事件: <strong>{{ tokenCount }}</strong></span>
            <span>节点更新: <strong>{{ updateCount }}</strong></span>
          </div>
        </template>
      </div>
    </div>
  </section>
</template>

<script setup>
import { ref, computed, watch, nextTick } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: false },
  activeTab: { type: String, default: 'metrics' },
  nodeMetrics: { type: Array, default: () => [] },
  streamLogs: { type: Array, default: () => [] },
  threadId: { type: String, default: '' },
  workflowStatus: { type: String, default: '' }
})

defineEmits(['update:open', 'update:activeTab', 'clear-logs'])

const logListRef = ref(null)

const totalDuration = computed(() => {
  const total = props.nodeMetrics.reduce((sum, m) => sum + (m.duration_ms || 0), 0)
  return formatDuration(total)
})

const totalTokens = computed(() => {
  return props.nodeMetrics.reduce((sum, m) => sum + (m.total_tokens || 0), 0)
})

const tokenCount = computed(() => props.streamLogs.filter(l => l.type === 'llm_token').length)
const updateCount = computed(() => props.streamLogs.filter(l => l.type === 'update').length)

watch(
  () => props.streamLogs.length,
  () => {
    if (props.open && props.activeTab === 'logs') {
      nextTick(() => {
        if (logListRef.value) {
          logListRef.value.scrollTop = logListRef.value.scrollHeight
        }
      })
    }
  }
)

function formatDuration(ms) {
  if (!ms) return '0ms'
  if (ms < 1000) return `${Math.round(ms)}ms`
  return `${(ms / 1000).toFixed(2)}s`
}

function getNodeDisplayName(nodeName) {
  const nameMap = {
    product_insight: '商品痛点洞察',
    plan_topics: '爆款选题策划',
    write_draft: '多平台文案创作',
    compliance_critic: '合规与质量质检',
    extract_visuals: '提取配图要点',
    generate_images: '生成配图'
  }
  return nameMap[nodeName] || nodeName
}

function formatLogData(data) {
  if (!data) return ''
  try {
    const str = JSON.stringify(data, null, 2)
    return str.length > 900 ? str.slice(0, 900) + '\n... (数据已截断)' : str
  } catch {
    return String(data)
  }
}
</script>

<style scoped>
.dev-console {
  margin-top: 24px;
  background: var(--bg-surface);
  border: 1px solid var(--border-color);
  border-radius: var(--radius-card);
  overflow: hidden;
  box-shadow: var(--shadow-card);
}

.console-header {
  padding: 14px 20px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  cursor: pointer;
  user-select: none;
  transition: background 0.18s;
}

.console-header:hover {
  background: #fdfbfa;
}

.console-title-group {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}

.console-icon {
  width: 28px;
  height: 28px;
  border-radius: 8px;
  background: var(--bg-subtle);
  color: var(--text-secondary);
  display: inline-flex;
  align-items: center;
  justify-content: center;
}

.console-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--text-primary);
}

.console-pill {
  font-size: 12px;
  color: var(--text-secondary);
  background: #faf7f5;
  border: 1px solid #ede6e2;
  padding: 2px 10px;
  border-radius: 9999px;
}

.console-pill.accent {
  background: var(--brand-soft-bg);
  border-color: var(--brand-soft-border);
  color: var(--brand-primary);
  font-weight: 600;
}

.console-right {
  display: flex;
  align-items: center;
  gap: 6px;
  color: var(--text-muted);
  font-size: 12.5px;
}

.chevron {
  transition: transform 0.2s ease;
}

.chevron.rotated {
  transform: rotate(180deg);
}

.console-body {
  border-top: 1px solid #f4efec;
  padding: 16px 20px 20px;
}

.console-tabs-bar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 16px;
}

.console-tabs {
  display: inline-flex;
  background: #f4f4f5;
  padding: 3px;
  border-radius: 10px;
}

.c-tab {
  border: none;
  background: transparent;
  padding: 6px 14px;
  border-radius: 8px;
  font-size: 12.5px;
  font-weight: 600;
  color: var(--text-secondary);
  cursor: pointer;
  transition: all 0.18s;
}

.c-tab.active {
  background: #ffffff;
  color: var(--text-primary);
  box-shadow: 0 1px 4px rgba(24, 24, 27, 0.08);
}

.clear-btn {
  border: 1px solid #e4e4e7;
  background: #fff;
  color: var(--text-secondary);
  font-size: 12px;
  padding: 5px 12px;
  border-radius: 8px;
  cursor: pointer;
  transition: all 0.18s;
}

.clear-btn:hover {
  border-color: #fecdd3;
  color: #e11d48;
  background: #fff1f2;
}

.empty-tip {
  text-align: center;
  padding: 28px 16px;
  color: var(--text-muted);
  font-size: 13px;
}

.summary-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 12px;
  margin-bottom: 14px;
}

.summary-box {
  background: #faf7f5;
  border: 1px solid #efe7e3;
  border-radius: 12px;
  padding: 14px;
  text-align: center;
}

.summary-val {
  font-size: 20px;
  font-weight: 700;
  color: var(--brand-primary);
}

.summary-label {
  font-size: 12px;
  color: var(--text-secondary);
  margin-top: 3px;
}

.metrics-rows {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.metric-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  flex-wrap: wrap;
  gap: 10px;
  padding: 11px 14px;
  border-radius: 10px;
  border: 1px solid #f0e8e4;
  background: #ffffff;
  font-size: 13px;
}

.metric-name {
  font-weight: 600;
  color: var(--text-primary);
}

.metric-kv {
  display: flex;
  align-items: center;
  flex-wrap: wrap;
  gap: 14px;
  color: var(--text-secondary);
  font-size: 12.5px;
}

.metric-kv strong {
  color: var(--text-primary);
}

.metric-kv strong.accent {
  color: var(--brand-primary);
}

.model-tag {
  background: #f4f4f5;
  color: #52525b;
  padding: 2px 8px;
  border-radius: 6px;
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
  font-size: 11px;
}

.debug-strip {
  margin-top: 14px;
  padding: 10px 14px;
  border-radius: 10px;
  background: #fafafa;
  border: 1px dashed #e4e4e7;
  display: flex;
  flex-wrap: wrap;
  gap: 18px;
  font-size: 12px;
  color: var(--text-secondary);
  font-family: ui-monospace, SFMono-Regular, Menlo, monospace;
}

/* 深色日志终端 */
.log-terminal {
  max-height: 360px;
  overflow-y: auto;
  background: #141417;
  border-radius: 12px;
  padding: 12px;
  font-family: ui-monospace, SFMono-Regular, Menlo, Consolas, monospace;
  font-size: 12px;
}

.log-line {
  padding: 7px 10px;
  border-bottom: 1px solid #232329;
  border-left: 3px solid #3f3f46;
}

.log-line:last-child {
  border-bottom: none;
}

.log-meta {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 3px;
}

.log-time {
  color: #71717a;
  font-size: 11px;
}

.log-badge {
  font-size: 10px;
  padding: 1px 6px;
  border-radius: 4px;
  font-weight: 600;
  text-transform: uppercase;
  background: #3f3f46;
  color: #fff;
}

.badge-init, .badge-done { background: #16a34a; }
.badge-start, .badge-node_start, .badge-node_end { background: #2563eb; }
.badge-resume, .badge-update { background: #7c3aed; }
.badge-llm_start { background: #ea580c; }
.badge-llm_token { background: #22c55e; color: #052e16; }
.badge-llm_end { background: #eab308; color: #422006; }
.badge-error { background: #e11d48; }

.log-type-done, .log-type-init { border-left-color: #16a34a; }
.log-type-llm_token { border-left-color: #22c55e; }
.log-type-update, .log-type-resume { border-left-color: #7c3aed; }
.log-type-error { border-left-color: #e11d48; background: rgba(225, 29, 72, 0.12); }

.log-src {
  font-size: 10px;
  color: #a1a1aa;
  background: #27272a;
  padding: 1px 6px;
  border-radius: 4px;
}

.log-msg {
  color: #e4e4e7;
  word-break: break-word;
}

.log-token {
  color: #86efac;
}

.log-json {
  margin: 5px 0 0;
  padding: 8px;
  background: #1c1c21;
  border-radius: 6px;
  color: #a1a1aa;
  font-size: 11px;
  white-space: pre-wrap;
  max-height: 140px;
  overflow-y: auto;
}

.log-stats {
  margin-top: 10px;
  display: flex;
  flex-wrap: wrap;
  gap: 20px;
  font-size: 12px;
  color: var(--text-secondary);
}

.log-stats strong {
  color: var(--text-primary);
}

@media (max-width: 640px) {
  .summary-grid {
    grid-template-columns: 1fr;
  }
}
</style>
