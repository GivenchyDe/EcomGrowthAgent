<template>
  <!-- 登录/注册页面 -->
  <AuthPage v-if="!isLoggedIn" @auth-success="handleAuthSuccess" />

  <!-- 主工作台页面 -->
  <div v-else class="app-layout">
    <!-- 左侧历史与品牌侧边栏 -->
    <SidebarNav
      :open="sidebarOpen"
      :threads="threadList"
      :active-thread-id="threadId"
      :loading="loadingThreads"
      :username="currentUsername"
      @toggle="sidebarOpen = !sidebarOpen"
      @new-workflow="handleNewWorkflow"
      @select-thread="handleSwitchThread"
      @delete-thread="handleDeleteThread"
      @refresh="fetchThreadList"
      @logout="handleLogout"
    />

    <!-- 右侧主内容区 -->
    <div class="main-content">
      <!-- 顶部 Sticky 导航条 -->
      <header class="topbar">
        <div class="topbar-left">
          <button
            type="button"
            class="mobile-menu-btn"
            aria-label="打开历史侧边栏"
            @click="sidebarOpen = !sidebarOpen"
          >
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="3" y1="6" x2="21" y2="6" stroke-linecap="round"/>
              <line x1="3" y1="12" x2="21" y2="12" stroke-linecap="round"/>
              <line x1="3" y1="18" x2="21" y2="18" stroke-linecap="round"/>
            </svg>
          </button>
          <span class="topbar-title">
            {{ currentStep === 0 ? '内容创作工作台' : (topicDirection || '进行中的创作') }}
          </span>
          <span
            v-if="currentStep > 0"
            class="topbar-status-pill"
            :class="{ done: currentStep === 4 }"
          >
            {{ stepStatusLabel }}
          </span>
        </div>

        <div class="topbar-actions">
          <button
            type="button"
            class="topbar-pill-btn"
            :class="{ active: devPanelOpen && devPanelTab === 'metrics' }"
            @click="openDevPanel('metrics')"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <line x1="18" y1="20" x2="18" y2="10" stroke-linecap="round"/>
              <line x1="12" y1="20" x2="12" y2="4" stroke-linecap="round"/>
              <line x1="6" y1="20" x2="6" y2="14" stroke-linecap="round"/>
            </svg>
            <span class="pill-text">执行指标</span>
            <span v-if="nodeMetrics.length > 0" class="pill-count">{{ nodeMetrics.length }}</span>
          </button>
          <button
            type="button"
            class="topbar-pill-btn"
            :class="{ active: devPanelOpen && devPanelTab === 'logs' }"
            @click="openDevPanel('logs')"
          >
            <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
              <polyline points="4 17 10 11 4 5" stroke-linecap="round" stroke-linejoin="round"/>
              <line x1="12" y1="19" x2="20" y2="19" stroke-linecap="round"/>
            </svg>
            <span class="pill-text">流式日志</span>
            <span v-if="streamLogs.length > 0" class="pill-count">{{ streamLogs.length }}</span>
          </button>
        </div>
      </header>

      <main class="workspace-container">
        <!-- 5 步胶囊进度条 -->
        <WorkflowStepper
          :current-step="currentStep"
          :topic-direction="topicDirection"
          :selected-topic="selectedTopic"
        />

        <!-- 全局消息提示 -->
        <div v-if="message" :class="['toast-banner', `toast-${messageType}`]">
          <span>{{ message }}</span>
        </div>

        <!-- 步骤 0: 输入主题（灵感启动台） -->
        <section v-if="currentStep === 0" class="card launcher-card">
          <div class="launcher-badge">AI 爆款内容工厂</div>
          <h1 class="launcher-title">今天想创作什么爆款内容？</h1>
          <p class="launcher-desc">输入一个主题方向，AI 将依次为你策划选题、流式撰稿并生成 3:4 小红书配图</p>

          <div class="launcher-input-bar">
            <span class="launcher-input-icon" aria-hidden="true">
              <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M12 2L14.8 8.6L22 9.3L16.5 14L18.2 21L12 17.3L5.8 21L7.5 14L2 9.3L9.2 8.6L12 2Z" stroke-linejoin="round"/>
              </svg>
            </span>
            <input
              v-model="topicDirection"
              type="text"
              placeholder="例如：AI 效率工具、职场向上管理、极简家居好物..."
              @keyup.enter="handleStart"
            />
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!topicDirection.trim() || loading"
              @click="handleStart"
            >
              <span>{{ loading ? '生成中...' : '开始创作' }}</span>
              <svg v-if="!loading" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M5 12h14m-6-6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
          </div>

          <div class="quick-chips">
            <span class="quick-chips-label">热门灵感：</span>
            <button
              v-for="tag in inspirationTags"
              :key="tag"
              type="button"
              class="chip-btn"
              @click="topicDirection = tag"
            >
              {{ tag }}
            </button>
          </div>
        </section>

        <!-- 步骤 1: 选择选题 -->
        <section v-if="currentStep === 1" class="card">
          <div class="card-head">
            <div>
              <div class="card-title">挑选一个爆款选题</div>
              <div class="card-subtitle">点击选中最吸引你的标题，AI 将基于该选题为你撰写完整长文</div>
            </div>
          </div>

          <div v-if="loading && streamingTopicsText" class="streaming-content">
            <div class="streaming-label">AI 正在策划候选选题...</div>
            <div class="streaming-text">
              {{ streamingTopicsText }}
              <span class="typing-cursor"></span>
            </div>
          </div>

          <div v-else-if="loading && generatedTopics.length === 0 && !streamingTopicsText" class="loading-box">
            <div class="loading-spinner"></div>
            <p>AI 正在结合小红书爆款公式构思选题...</p>
          </div>

          <div v-else class="topic-list">
            <div
              v-for="(topic, index) in generatedTopics"
              :key="index"
              class="topic-item"
              :class="{ selected: selectedTopic === topic }"
              @click="selectedTopic = topic"
            >
              <span class="topic-index">0{{ index + 1 }}</span>
              <span class="topic-text">{{ topic }}</span>
              <span class="topic-check" aria-hidden="true">
                <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                  <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </span>
            </div>

            <div v-if="loading && generatedTopics.length > 0" class="loading-inline">
              <div class="loading-spinner-sm"></div>
              <span>正在生成更多选题...</span>
            </div>
          </div>

          <div class="btn-group">
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!selectedTopic || loading"
              @click="handleSelectTopic"
            >
              <span>确认选题并撰写</span>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M5 12h14m-6-6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
            <button type="button" class="btn btn-secondary" @click="handleReset">
              重新输入主题
            </button>
          </div>
        </section>

        <!-- 步骤 2: 审核文章 -->
        <section v-if="currentStep === 2" class="card">
          <div class="card-head">
            <div>
              <div class="card-title">审核文章草稿</div>
              <div class="card-subtitle">确认内容满意后点击通过，或输入修改意见让 AI 针对性重写</div>
            </div>
            <div v-if="articleContent" class="article-meta-bar">
              <span class="word-count-pill">{{ articleContent.length }} 字</span>
              <button type="button" class="btn btn-secondary btn-sm" @click="copyArticle">
                {{ copied ? '✓ 已复制' : '复制文案' }}
              </button>
            </div>
          </div>

          <div v-if="loading && !articleContent" class="loading-box">
            <div class="loading-spinner"></div>
            <p>AI 正在为你流式撰写爆款文章...</p>
          </div>

          <template v-else>
            <div class="article-content">
              {{ articleContent }}
              <span v-if="loading" class="typing-cursor"></span>
            </div>

            <div class="feedback-section">
              <div class="feedback-header">
                <label for="review-feedback">修改意见（驳回重写时可选填）</label>
                <div class="feedback-chips">
                  <button
                    v-for="tip in quickFeedbacks"
                    :key="tip"
                    type="button"
                    class="feedback-chip"
                    :disabled="loading"
                    @click="appendFeedback(tip)"
                  >
                    + {{ tip }}
                  </button>
                </div>
              </div>
              <textarea
                id="review-feedback"
                v-model="feedback"
                class="textarea"
                placeholder="例如：开头更有悬念感，增加具体实操步骤，语气更像朋友聊天..."
                :disabled="loading"
              ></textarea>
            </div>

            <div class="btn-group">
              <button
                type="button"
                class="btn btn-success"
                :disabled="loading"
                @click="handleApprove"
              >
                <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5">
                  <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
                <span>通过并生成配图</span>
              </button>
              <button
                type="button"
                class="btn btn-outline-danger"
                :disabled="loading"
                @click="handleReject"
              >
                驳回并重写
              </button>
            </div>
          </template>
        </section>

        <!-- 步骤 3: 生成配图中 -->
        <section v-if="currentStep === 3" class="card">
          <div class="card-head">
            <div>
              <div class="card-title">正在并行生成小红书配图</div>
              <div class="card-subtitle">AI 正在根据文章提炼的视觉要点绘制 3:4 竖版高清配图，预计需要 15–30 秒</div>
            </div>
          </div>

          <div v-if="visualPoints.length > 0" class="visual-summary">
            <div class="visual-summary-title">已提炼的视觉配图要点</div>
            <ul class="visual-summary-list">
              <li v-for="(point, index) in visualPoints" :key="index">
                <span class="visual-point-index">{{ index + 1 }}</span>
                <span class="visual-point-text">{{ point }}</span>
              </li>
            </ul>
          </div>

          <div class="skeleton-grid">
            <div v-for="n in 3" :key="n" class="skeleton-card">
              <div class="loading-spinner-sm"></div>
              <span>{{ n === 1 ? '绘制封面图中...' : `绘制配图 ${n} 中...` }}</span>
            </div>
          </div>
        </section>

        <!-- 步骤 4: 成品交付 -->
        <template v-if="currentStep === 4">
          <!-- 配图画廊 -->
          <section v-if="imageUrls.length > 0" class="card">
            <div class="card-head">
              <div>
                <div class="card-title">小红书配图成品（{{ imageUrls.length }} 张）</div>
                <div class="card-subtitle">点击图片可放大预览细节，悬停可一键下载原图</div>
              </div>
            </div>
            <div class="image-grid">
              <div
                v-for="(url, index) in imageUrls"
                :key="index"
                class="image-item"
                @click="openLightbox(index)"
              >
                <span v-if="index === 0" class="cover-badge">封面图</span>
                <img :src="url" :alt="'配图 ' + (index + 1)" />
                <div class="image-overlay">
                  <button type="button" class="overlay-btn" @click.stop="openLightbox(index)">
                    放大预览
                  </button>
                  <a
                    :href="url"
                    :download="`selfmedia_image_${index + 1}.png`"
                    class="overlay-btn"
                    @click.stop
                  >
                    下载
                  </a>
                </div>
              </div>
            </div>
          </section>

          <!-- 最终文章 -->
          <section class="card">
            <div class="card-head">
              <div>
                <div class="card-title">最终文章正文</div>
                <div class="card-subtitle">可直接复制到小红书发布</div>
              </div>
              <div class="article-meta-bar">
                <span class="word-count-pill">{{ articleContent.length }} 字</span>
                <button type="button" class="btn btn-primary btn-sm" @click="copyArticle">
                  {{ copied ? '✓ 已复制全文' : '一键复制全文' }}
                </button>
              </div>
            </div>
            <div class="article-content">{{ articleContent }}</div>

            <div v-if="visualPoints.length > 0" class="visual-summary" style="margin-top: 20px; margin-bottom: 0;">
              <div class="visual-summary-title">配图视觉要点参考</div>
              <ul class="visual-summary-list">
                <li v-for="(point, index) in visualPoints" :key="index">
                  <span class="visual-point-index">{{ index + 1 }}</span>
                  <span class="visual-point-text">{{ point }}</span>
                </li>
              </ul>
            </div>

            <div class="btn-group">
              <button type="button" class="btn btn-primary" @click="handleReset">
                开始新的创作
              </button>
            </div>
          </section>
        </template>

        <!-- 开发者指标与流式日志面板（默认折叠） -->
        <DevConsolePanel
          v-model:open="devPanelOpen"
          v-model:active-tab="devPanelTab"
          :node-metrics="nodeMetrics"
          :stream-logs="streamLogs"
          :thread-id="threadId"
          :workflow-status="workflowStatus"
          @clear-logs="clearStreamLogs"
        />
      </main>
    </div>

    <!-- 配图放大预览弹窗 -->
    <ImageLightbox
      :visible="lightboxVisible"
      :images="imageUrls"
      v-model:current-index="lightboxIndex"
      @close="lightboxVisible = false"
    />
  </div>
</template>

<script setup>
import { ref, computed, onMounted, onUnmounted, watch } from 'vue'
import AuthPage from './components/AuthPage.vue'
import SidebarNav from './components/SidebarNav.vue'
import WorkflowStepper from './components/WorkflowStepper.vue'
import ImageLightbox from './components/ImageLightbox.vue'
import DevConsolePanel from './components/DevConsolePanel.vue'
import {
  getWorkflowState,
  getAllThreads,
  deleteThread,
  streamStartWorkflow,
  streamSelectTopic,
  streamApproveArticle,
  streamRejectArticle,
  logout,
  isLoggedIn as checkLoggedIn,
  getCurrentUser
} from './api.js'

// ============== 快捷灵感与审稿标签 ==============
const inspirationTags = ['AI 效率工具', '职场向上管理', 'Python 实战技巧', '极简家居好物', '周末咖啡探店']
const quickFeedbacks = ['语言更口语化', '增加实操步骤', '开头更有悬念', '精简篇幅']

// ============== 认证状态 ==============
const isLoggedIn = ref(false)
const currentUsername = ref('')

async function checkAuth() {
  if (checkLoggedIn()) {
    try {
      const user = await getCurrentUser()
      currentUsername.value = user.username
      isLoggedIn.value = true
    } catch {
      isLoggedIn.value = false
    }
  }
}

function handleAuthSuccess(user) {
  currentUsername.value = user.username
  isLoggedIn.value = true
}

function handleLogout() {
  logout()
  isLoggedIn.value = false
  currentUsername.value = ''
  handleReset()
  threadList.value = []
}

function onAuthLogout() {
  isLoggedIn.value = false
  currentUsername.value = ''
}

onMounted(() => {
  checkAuth()
  window.addEventListener('auth:logout', onAuthLogout)
})

onUnmounted(() => {
  window.removeEventListener('auth:logout', onAuthLogout)
})

watch(isLoggedIn, (newVal) => {
  if (newVal) {
    fetchThreadList()
  }
})

// ============== 界面交互状态 ==============
const sidebarOpen = ref(true)
const loadingThreads = ref(false)
const threadList = ref([])

const devPanelOpen = ref(false)
const devPanelTab = ref('metrics')
const streamLogs = ref([])

const copied = ref(false)
const lightboxVisible = ref(false)
const lightboxIndex = ref(0)

function openDevPanel(tab) {
  if (devPanelOpen.value && devPanelTab.value === tab) {
    devPanelOpen.value = false
  } else {
    devPanelTab.value = tab
    devPanelOpen.value = true
  }
}

function openLightbox(index) {
  lightboxIndex.value = index
  lightboxVisible.value = true
}

async function copyArticle() {
  if (!articleContent.value) return
  try {
    await navigator.clipboard.writeText(articleContent.value)
    copied.value = true
    setTimeout(() => { copied.value = false }, 2000)
  } catch {
    showMessage('复制失败，请手动选中复制', 'error')
  }
}

function appendFeedback(tip) {
  feedback.value = feedback.value ? `${feedback.value}；${tip}` : tip
}

// ============== 流式日志 ==============
function addStreamLog(type, data, source = '') {
  const now = new Date()
  const time = now.toLocaleTimeString('zh-CN', {
    hour12: false,
    hour: '2-digit',
    minute: '2-digit',
    second: '2-digit',
    fractionalSecondDigits: 3
  })

  const log = {
    type,
    time,
    source,
    ...(type === 'llm_token' ? { content: data } : { data, message: getLogMessage(type, data) })
  }

  streamLogs.value.push(log)
  if (streamLogs.value.length > 500) {
    streamLogs.value = streamLogs.value.slice(-400)
  }
}

function getLogMessage(type, data) {
  const messages = {
    init: `工作流初始化 - Thread ID: ${data?.thread_id || ''}`,
    start: `开始执行 - 模式: ${data?.stream_mode || ''}`,
    resume: `恢复工作流 - 操作: ${data?.action || ''}`,
    update: `节点更新 - ${data?.node || ''}`,
    state: '状态快照更新',
    node_start: `节点开始 - ${data?.node || ''}`,
    node_end: `节点结束 - ${data?.node || ''}`,
    llm_start: `LLM 开始调用 - ${data?.model || ''}`,
    llm_end: 'LLM 调用结束',
    done: `执行完成 - 状态: ${data?.status || ''}`,
    error: `错误: ${data?.message || data || ''}`
  }
  return messages[type] || type
}

function clearStreamLogs() {
  streamLogs.value = []
}

// ============== 工作流状态 ==============
const currentStep = ref(0)
const loading = ref(false)
const message = ref('')
const messageType = ref('info')

const threadId = ref('')
const workflowStatus = ref('')
const interruptInfo = ref(null)

const topicDirection = ref('')
const generatedTopics = ref([])
const selectedTopic = ref('')
const streamingTopicsText = ref('')
const articleContent = ref('')
const feedback = ref('')
const imageUrls = ref([])
const visualPoints = ref([])
const nodeMetrics = ref([])

const stepStatusLabel = computed(() => {
  const labels = {
    1: '等待选题',
    2: '等待审稿',
    3: '生图中',
    4: '已完成'
  }
  return labels[currentStep.value] || '进行中'
})

function showMessage(msg, type = 'info') {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    if (message.value === msg) {
      message.value = ''
    }
  }, 5000)
}

// ============== 工作流操作 ==============
async function handleStart() {
  if (!topicDirection.value.trim()) return

  loading.value = true
  message.value = ''
  generatedTopics.value = []
  streamingTopicsText.value = ''
  currentStep.value = 1

  try {
    await streamStartWorkflow(topicDirection.value, {
      onInit: (data) => {
        threadId.value = data.thread_id
        addStreamLog('init', data, 'start')
      },
      onStart: (data) => addStreamLog('start', data, 'start'),
      onNodeStart: (data) => addStreamLog('node_start', data, 'start'),
      onNodeEnd: (data) => {
        addStreamLog('node_end', data, 'start')
        if (data.metrics) {
          nodeMetrics.value = [...nodeMetrics.value, data.metrics]
        }
      },
      onLlmStart: (data) => addStreamLog('llm_start', data, 'start'),
      onLlmToken: (content) => addStreamLog('llm_token', content, 'start'),
      onLlmEnd: (data) => addStreamLog('llm_end', data, 'start'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'start')
        if (node === 'topic_selection' || node === 'plan_topics' || node.includes('plan_topics')) {
          if (output.generated_topics?.length > 0) {
            generatedTopics.value = output.generated_topics
          }
        }
        if (output.node_metrics) {
          nodeMetrics.value = output.node_metrics
        }
      },
      onState: (data) => addStreamLog('state', data, 'start'),
      onDone: (data) => {
        addStreamLog('done', data, 'start')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info
        if (data.interrupt_info?.options?.length > 0 && generatedTopics.value.length === 0) {
          generatedTopics.value = data.interrupt_info.options
        }
        if (data.values?.generated_topics?.length > 0) {
          generatedTopics.value = data.values.generated_topics
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = data.values.node_metrics
        }
        streamingTopicsText.value = ''
        loading.value = false
        showMessage('选题已生成，请选择一个继续', 'success')
        fetchThreadList()
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'start')
        loading.value = false
        streamingTopicsText.value = ''
        currentStep.value = 0
        showMessage(`启动失败: ${errorMsg}`, 'error')
      }
    }, 'updates')
  } catch (error) {
    loading.value = false
    streamingTopicsText.value = ''
    currentStep.value = 0
    showMessage(`启动失败: ${error.message}`, 'error')
  }
}

async function handleSelectTopic() {
  if (!selectedTopic.value) return

  loading.value = true
  currentStep.value = 2
  articleContent.value = ''

  try {
    await streamSelectTopic(threadId.value, selectedTopic.value, {
      onResume: (data) => addStreamLog('resume', data, 'select_topic'),
      onStart: (data) => addStreamLog('start', data, 'select_topic'),
      onNodeStart: (data) => addStreamLog('node_start', data, 'select_topic'),
      onNodeEnd: (data) => addStreamLog('node_end', data, 'select_topic'),
      onLlmStart: (data) => addStreamLog('llm_start', data, 'select_topic'),
      onLlmToken: (content) => {
        articleContent.value += content
        addStreamLog('llm_token', content, 'select_topic')
      },
      onLlmEnd: (data) => addStreamLog('llm_end', data, 'select_topic'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'select_topic')
        if (node === 'write_draft' && output.article_content) {
          articleContent.value = output.article_content
        }
        if (output.node_metrics) {
          nodeMetrics.value = output.node_metrics
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'select_topic')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info
        if (data.values?.article_content) {
          articleContent.value = data.values.article_content
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = data.values.node_metrics
        }
        loading.value = false
        showMessage('文章草稿已生成，请审核', 'success')
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'select_topic')
        loading.value = false
        currentStep.value = 1
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    }, 'events')
  } catch (error) {
    loading.value = false
    showMessage(`操作失败: ${error.message}`, 'error')
    currentStep.value = 1
  }
}

async function handleApprove() {
  loading.value = true
  currentStep.value = 3

  try {
    await streamApproveArticle(threadId.value, {
      onResume: (data) => addStreamLog('resume', data, 'approve'),
      onStart: (data) => addStreamLog('start', data, 'approve'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'approve')
        if (output.visual_points) {
          visualPoints.value = output.visual_points
        }
        if (output.image_urls) {
          imageUrls.value = output.image_urls
        }
        if (output.node_metrics) {
          nodeMetrics.value = output.node_metrics
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'approve')
        workflowStatus.value = data.status
        if (data.is_completed) {
          articleContent.value = data.values?.article_content || articleContent.value
          imageUrls.value = data.values?.image_urls || []
          visualPoints.value = data.values?.visual_points || []
          if (data.values?.node_metrics) {
            nodeMetrics.value = data.values.node_metrics
          }
          currentStep.value = 4
          showMessage('创作已完成！', 'success')
          fetchThreadList()
        }
        loading.value = false
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'approve')
        loading.value = false
        currentStep.value = 2
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    }, 'updates')
  } catch (error) {
    loading.value = false
    currentStep.value = 2
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

async function handleReject() {
  loading.value = true
  articleContent.value = ''
  const currentFeedback = feedback.value
  feedback.value = ''

  try {
    await streamRejectArticle(threadId.value, currentFeedback, {
      onResume: (data) => addStreamLog('resume', data, 'reject'),
      onStart: (data) => addStreamLog('start', data, 'reject'),
      onNodeStart: (data) => addStreamLog('node_start', data, 'reject'),
      onNodeEnd: (data) => addStreamLog('node_end', data, 'reject'),
      onLlmStart: (data) => addStreamLog('llm_start', data, 'reject'),
      onLlmToken: (content) => {
        articleContent.value += content
        addStreamLog('llm_token', content, 'reject')
      },
      onLlmEnd: (data) => addStreamLog('llm_end', data, 'reject'),
      onUpdate: (node, output) => {
        addStreamLog('update', { node, output }, 'reject')
        if (node === 'write_draft' && output.article_content) {
          articleContent.value = output.article_content
        }
        if (output.node_metrics) {
          nodeMetrics.value = output.node_metrics
        }
      },
      onDone: (data) => {
        addStreamLog('done', data, 'reject')
        workflowStatus.value = data.status
        interruptInfo.value = data.interrupt_info
        if (data.values?.article_content) {
          articleContent.value = data.values.article_content
        }
        if (data.values?.node_metrics) {
          nodeMetrics.value = data.values.node_metrics
        }
        loading.value = false
        showMessage('文章已按意见重写，请重新审核', 'info')
      },
      onError: (errorMsg) => {
        addStreamLog('error', { message: errorMsg }, 'reject')
        loading.value = false
        showMessage(`操作失败: ${errorMsg}`, 'error')
      }
    }, 'events')
  } catch (error) {
    loading.value = false
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

function handleReset() {
  currentStep.value = 0
  threadId.value = ''
  workflowStatus.value = ''
  interruptInfo.value = null
  topicDirection.value = ''
  generatedTopics.value = []
  selectedTopic.value = ''
  streamingTopicsText.value = ''
  articleContent.value = ''
  feedback.value = ''
  imageUrls.value = []
  visualPoints.value = []
  nodeMetrics.value = []
  message.value = ''
  streamLogs.value = []
}

function handleNewWorkflow() {
  handleReset()
  fetchThreadList()
}

async function fetchThreadList() {
  loadingThreads.value = true
  try {
    const result = await getAllThreads()
    threadList.value = result.threads || []
  } catch (error) {
    console.error('获取历史记录失败:', error)
  } finally {
    loadingThreads.value = false
  }
}

async function handleSwitchThread(targetThreadId) {
  if (targetThreadId === threadId.value) return

  loading.value = true
  message.value = ''

  try {
    const state = await getWorkflowState(targetThreadId)

    threadId.value = targetThreadId
    workflowStatus.value = state.status
    interruptInfo.value = state.interrupt_info

    const values = state.values || {}
    topicDirection.value = values.topic_direction || ''
    generatedTopics.value = values.generated_topics || []
    selectedTopic.value = values.selected_topic || ''
    articleContent.value = values.article_content || ''
    imageUrls.value = values.image_urls || []
    visualPoints.value = values.visual_points || []
    feedback.value = ''

    streamingTopicsText.value = ''
    streamLogs.value = []

    const rawMetrics = state.node_metrics || values.node_metrics || []
    nodeMetrics.value = rawMetrics.map(m => ({
      node_name: m.node_name || '',
      duration_ms: m.duration_ms || 0,
      input_tokens: m.input_tokens || 0,
      output_tokens: m.output_tokens || 0,
      total_tokens: m.total_tokens || 0,
      start_time: m.start_time || '',
      end_time: m.end_time || '',
      model: m.model || ''
    }))

    currentStep.value = determineCurrentStep(state)
    showMessage('已切换到历史创作', 'success')
  } catch (error) {
    showMessage(`切换失败: ${error.response?.data?.detail || error.message}`, 'error')
  } finally {
    loading.value = false
  }
}

function determineCurrentStep(state) {
  const values = state.values || {}
  const interrupt = state.interrupt_info
  if (state.is_completed) return 4
  if (interrupt) {
    if (interrupt.action_required === 'select_topic') return 1
    if (interrupt.action_required === 'review') return 2
  }
  if (values.image_urls?.length > 0) return 4
  if (values.article_content) return 2
  if (values.generated_topics?.length > 0) return 1
  return 0
}

async function handleDeleteThread(targetThreadId) {
  if (!confirm('确定要删除这条历史记录吗？')) return

  try {
    await deleteThread(targetThreadId)
    if (targetThreadId === threadId.value) {
      handleReset()
    }
    await fetchThreadList()
    showMessage('删除成功', 'success')
  } catch (error) {
    showMessage(`删除失败: ${error.response?.data?.detail || error.message}`, 'error')
  }
}
</script>
