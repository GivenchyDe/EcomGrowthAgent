<template>
  <!-- 移动端遮罩 -->
  <div
    v-if="open"
    class="sidebar-backdrop"
    @click="$emit('toggle')"
  ></div>

  <aside class="sidebar" :class="{ collapsed: !open }">
    <!-- 顶部品牌与折叠按钮 -->
    <div class="sidebar-top">
      <div v-if="open" class="sidebar-brand" @click="$emit('new-workflow')">
        <div class="brand-icon" aria-hidden="true">
          <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
            <path d="M12 2L14.8 8.6L22 9.3L16.5 14L18.2 21L12 17.3L5.8 21L7.5 14L2 9.3L9.2 8.6L12 2Z" fill="currentColor"/>
          </svg>
        </div>
        <span class="brand-name">EcomGrowthAgent</span>
      </div>
      <button
        type="button"
        class="icon-btn collapse-btn"
        :title="open ? '收起侧边栏' : '展开侧边栏'"
        @click="$emit('toggle')"
      >
        <svg v-if="open" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M15 18l-6-6 6-6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
        <svg v-else width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M9 18l6-6-6-6" stroke-linecap="round" stroke-linejoin="round"/>
        </svg>
      </button>
    </div>

    <!-- 展开态主体 -->
    <div v-if="open" class="sidebar-body">
      <button type="button" class="new-btn" @click="$emit('new-workflow')">
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
          <path d="M12 5v14M5 12h14" stroke-linecap="round"/>
        </svg>
        <span>新建内容创作</span>
      </button>

      <div class="list-header">
        <span class="list-title">
          历史创作
          <span v-if="threads.length > 0" class="list-count">{{ threads.length }}</span>
        </span>
        <button
          type="button"
          class="icon-btn refresh-icon-btn"
          :class="{ spinning: loading }"
          :disabled="loading"
          title="刷新列表"
          @click="$emit('refresh')"
        >
          <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
            <path d="M23 4v6h-6M1 20v-6h6" stroke-linecap="round" stroke-linejoin="round"/>
            <path d="M3.51 9a9 9 0 0 1 14.85-3.36L23 10M1 14l4.64 4.36A9 9 0 0 0 20.49 15" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>

      <div class="thread-list">
        <div v-if="loading && threads.length === 0" class="state-box">
          <div class="mini-spinner"></div>
          <span>加载中...</span>
        </div>

        <div v-else-if="threads.length === 0" class="state-box">
          <svg width="28" height="28" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5">
            <path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>
            <polyline points="14 2 14 8 20 8"/>
          </svg>
          <span>暂无历史创作</span>
        </div>

        <div
          v-else
          v-for="thread in threads"
          :key="thread.thread_id"
          class="thread-card"
          :class="{ active: activeThreadId === thread.thread_id }"
          @click="$emit('select-thread', thread.thread_id)"
        >
          <div class="thread-top">
            <span
              class="status-dot"
              :class="thread.is_completed ? 'done' : 'active'"
              :title="thread.is_completed ? '已完成' : '进行中'"
            >
              <svg v-if="thread.is_completed" width="10" height="10" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3.2">
                <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </span>
            <span class="thread-title">{{ thread.topic_direction || '未命名创作' }}</span>
            <button
              type="button"
              class="delete-btn"
              title="删除记录"
              @click.stop="$emit('delete-thread', thread.thread_id)"
            >
              <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <polyline points="3 6 5 6 21 6"/>
                <path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6m3 0V4a1 1 0 0 1 1-1h6a1 1 0 0 1 1 1v2"/>
              </svg>
            </button>
          </div>
          <div class="thread-sub">{{ thread.selected_topic || formatStatus(thread.status) }}</div>
        </div>
      </div>
    </div>

    <!-- 折叠态快捷按钮 -->
    <div v-else class="sidebar-collapsed-body">
      <button
        type="button"
        class="collapsed-new-btn"
        title="新建内容创作"
        @click="$emit('new-workflow')"
      >
        <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.4">
          <path d="M12 5v14M5 12h14" stroke-linecap="round"/>
        </svg>
      </button>
    </div>

    <!-- 底部用户栏 -->
    <div class="sidebar-user" :class="{ compact: !open }">
      <div class="user-avatar" :title="username">
        {{ avatarLetter }}
      </div>
      <div v-if="open" class="user-meta">
        <span class="user-name">{{ username || '创作者' }}</span>
        <span class="user-role">已登录</span>
      </div>
      <button
        v-if="open"
        type="button"
        class="icon-btn logout-btn"
        title="退出登录"
        @click="$emit('logout')"
      >
        <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
          <path d="M9 21H5a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h4" stroke-linecap="round" stroke-linejoin="round"/>
          <polyline points="16 17 21 12 16 7" stroke-linecap="round" stroke-linejoin="round"/>
          <line x1="21" y1="12" x2="9" y2="12" stroke-linecap="round"/>
        </svg>
      </button>
    </div>
  </aside>
</template>

<script setup>
import { computed } from 'vue'

const props = defineProps({
  open: { type: Boolean, default: true },
  threads: { type: Array, default: () => [] },
  activeThreadId: { type: String, default: '' },
  loading: { type: Boolean, default: false },
  username: { type: String, default: '' }
})

defineEmits(['toggle', 'new-workflow', 'select-thread', 'delete-thread', 'refresh', 'logout'])

const avatarLetter = computed(() => {
  const name = (props.username || 'U').trim()
  return name.charAt(0).toUpperCase()
})

function formatStatus(status) {
  const map = {
    topics_generated: '等待选择选题',
    draft_written: '等待人工审稿',
    visuals_extracted: '生成配图中',
    completed: '创作已完成'
  }
  return map[status] || status || '进行中'
}
</script>

<style scoped>
.sidebar-backdrop {
  display: none;
}

.sidebar {
  width: 272px;
  height: 100vh;
  position: sticky;
  top: 0;
  background: var(--bg-surface);
  border-right: 1px solid var(--border-color);
  display: flex;
  flex-direction: column;
  flex-shrink: 0;
  transition: width 0.24s cubic-bezier(0.22, 1, 0.36, 1);
  z-index: 40;
}

.sidebar.collapsed {
  width: 66px;
}

.sidebar-top {
  height: 64px;
  padding: 0 16px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  border-bottom: 1px solid #f4efec;
  flex-shrink: 0;
}

.sidebar.collapsed .sidebar-top {
  justify-content: center;
  padding: 0;
}

.sidebar-brand {
  display: flex;
  align-items: center;
  gap: 9px;
  cursor: pointer;
}

.brand-icon {
  width: 32px;
  height: 32px;
  border-radius: 9px;
  background: var(--brand-gradient);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 6px 14px rgba(255, 36, 66, 0.24);
  flex-shrink: 0;
}

.brand-name {
  font-size: 16px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: var(--text-primary);
}

.icon-btn {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  border: 1px solid transparent;
  background: transparent;
  color: var(--text-secondary);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: all 0.18s ease;
}

.icon-btn:hover {
  background: var(--bg-subtle);
  color: var(--text-primary);
}

.sidebar-body {
  flex: 1;
  min-height: 0;
  display: flex;
  flex-direction: column;
  padding: 16px 14px 12px;
}

.new-btn {
  width: 100%;
  height: 42px;
  border: none;
  border-radius: 12px;
  background: var(--brand-gradient);
  color: #fff;
  font-size: 14px;
  font-weight: 600;
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 7px;
  cursor: pointer;
  box-shadow: var(--shadow-brand);
  transition: transform 0.18s ease, box-shadow 0.18s ease;
  margin-bottom: 18px;
  flex-shrink: 0;
}

.new-btn:hover {
  transform: translateY(-1px);
  box-shadow: 0 12px 24px rgba(255, 36, 66, 0.3);
}

.list-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding: 0 4px;
  margin-bottom: 10px;
}

.list-title {
  font-size: 12px;
  font-weight: 600;
  color: var(--text-muted);
  display: inline-flex;
  align-items: center;
  gap: 6px;
  letter-spacing: 0.02em;
}

.list-count {
  background: var(--bg-subtle);
  color: var(--text-secondary);
  font-size: 11px;
  padding: 1px 7px;
  border-radius: 9999px;
}

.refresh-icon-btn.spinning svg {
  animation: spin 0.8s linear infinite;
}

.thread-list {
  flex: 1;
  overflow-y: auto;
  display: flex;
  flex-direction: column;
  gap: 6px;
  padding-right: 2px;
}

.state-box {
  display: flex;
  flex-direction: column;
  align-items: center;
  justify-content: center;
  gap: 8px;
  padding: 40px 12px;
  color: var(--text-muted);
  font-size: 13px;
}

.mini-spinner {
  width: 18px;
  height: 18px;
  border: 2px solid #f0e8e4;
  border-top-color: var(--brand-primary);
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
}

.thread-card {
  position: relative;
  padding: 10px 12px;
  border-radius: 12px;
  border: 1px solid transparent;
  cursor: pointer;
  transition: all 0.18s ease;
}

.thread-card:hover {
  background: #faf7f5;
  border-color: #f0e8e4;
}

.thread-card.active {
  background: var(--brand-soft-bg);
  border-color: var(--brand-soft-border);
}

.thread-card.active::before {
  content: '';
  position: absolute;
  left: 0;
  top: 10px;
  bottom: 10px;
  width: 3px;
  border-radius: 0 3px 3px 0;
  background: var(--brand-primary);
}

.thread-top {
  display: flex;
  align-items: center;
  gap: 8px;
  margin-bottom: 3px;
}

.status-dot {
  width: 16px;
  height: 16px;
  border-radius: 50%;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.status-dot.done {
  background: #dcfce7;
  color: #16a34a;
}

.status-dot.active {
  background: #ffe4e6;
  position: relative;
}

.status-dot.active::after {
  content: '';
  width: 6px;
  height: 6px;
  border-radius: 50%;
  background: var(--brand-primary);
}

.thread-title {
  flex: 1;
  font-size: 13.5px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.thread-sub {
  padding-left: 24px;
  font-size: 12px;
  color: var(--text-muted);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.delete-btn {
  width: 24px;
  height: 24px;
  border: none;
  border-radius: 6px;
  background: transparent;
  color: var(--text-muted);
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  opacity: 0;
  transition: all 0.15s ease;
  flex-shrink: 0;
}

.thread-card:hover .delete-btn {
  opacity: 1;
}

.delete-btn:hover {
  background: #ffe4e6;
  color: #e11d48;
}

.sidebar-collapsed-body {
  flex: 1;
  display: flex;
  flex-direction: column;
  align-items: center;
  padding-top: 16px;
}

.collapsed-new-btn {
  width: 40px;
  height: 40px;
  border-radius: 12px;
  border: none;
  background: var(--brand-gradient);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  box-shadow: var(--shadow-brand);
}

/* 底部用户栏 */
.sidebar-user {
  padding: 12px 14px;
  border-top: 1px solid #f4efec;
  display: flex;
  align-items: center;
  gap: 10px;
  flex-shrink: 0;
}

.sidebar-user.compact {
  justify-content: center;
  padding: 12px 0;
}

.user-avatar {
  width: 34px;
  height: 34px;
  border-radius: 10px;
  background: #fff1f2;
  border: 1px solid #fecdd3;
  color: var(--brand-primary);
  font-size: 14px;
  font-weight: 700;
  display: flex;
  align-items: center;
  justify-content: center;
  flex-shrink: 0;
}

.user-meta {
  flex: 1;
  min-width: 0;
  display: flex;
  flex-direction: column;
}

.user-name {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--text-primary);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.user-role {
  font-size: 11px;
  color: var(--text-muted);
}

.logout-btn:hover {
  background: #fff1f2;
  color: #e11d48;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

@media (max-width: 900px) {
  .sidebar-backdrop {
    display: block;
    position: fixed;
    inset: 0;
    background: rgba(24, 24, 27, 0.35);
    backdrop-filter: blur(2px);
    z-index: 35;
  }

  .sidebar {
    position: fixed;
    left: 0;
    top: 0;
    bottom: 0;
    box-shadow: 12px 0 32px rgba(24, 24, 27, 0.12);
  }

  .sidebar.collapsed {
    width: 0;
    overflow: hidden;
    border-right: none;
  }
}
</style>
