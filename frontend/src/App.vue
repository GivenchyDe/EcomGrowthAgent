<template>
  <!-- 登录/注册页面 -->
  <AuthPage v-if="!isLoggedIn" @auth-success="handleAuthSuccess" />

  <!-- 主工作台页面 -->
  <div v-else class="app-layout">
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

    <div class="main-content">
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
            {{ currentStep === 0 ? '电商种草与合规营销工作台' : (topicDirection || '进行中的创作') }}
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
        <WorkflowStepper
          :current-step="currentStep"
          :topic-direction="topicDirection"
          :selected-topic="selectedTopic"
        />

        <div v-if="message" :class="['toast-banner', `toast-${messageType}`]">
          <span>{{ message }}</span>
        </div>

        <!-- 步骤 0: 商品档案录入 / 快捷主题启动台 -->
        <section v-if="currentStep === 0" class="card launcher-card">
          <div class="launcher-badge">E-Commerce Growth &amp; Compliance Multi-Agent</div>
          <h1 class="launcher-title">从商品洞察到合规种草，一站式生成</h1>
          <p class="launcher-desc">
            多智能体协作完成卖点提炼、爆款策划、多平台文案撰写、广告法合规自反思与 3:4 配图绘制
          </p>

          <div class="mode-switch">
            <button
              type="button"
              class="mode-btn"
              :class="{ active: inputMode === 'product' }"
              @click="inputMode = 'product'"
            >
              电商商品模式
            </button>
            <button
              type="button"
              class="mode-btn"
              :class="{ active: inputMode === 'quick' }"
              @click="inputMode = 'quick'"
            >
              快捷主题模式
            </button>
          </div>

          <!-- 电商商品档案模式 -->
          <div v-if="inputMode === 'product'" class="product-form">
            <div class="preset-bar">
              <span class="quick-chips-label">示例商品一键填充：</span>
              <button
                v-for="preset in productPresets"
                :key="preset.name"
                type="button"
                class="chip-btn"
                @click="applyPreset(preset)"
              >
                {{ preset.name }}
              </button>
            </div>

            <div class="product-grid">
              <div class="p-field">
                <label>商品名称 *</label>
                <input v-model="productForm.name" type="text" placeholder="例如：轻巧便携意式浓缩咖啡机" />
              </div>
              <div class="p-field">
                <label>商品类目</label>
                <input v-model="productForm.category" type="text" placeholder="例如：小家电 / 护肤美妆 / 家居" />
              </div>
              <div class="p-field">
                <label>价格带</label>
                <input v-model="productForm.price_range" type="text" placeholder="例如：299-399元" />
              </div>
              <div class="p-field">
                <label>目标人群</label>
                <input v-model="productForm.target_audience" type="text" placeholder="例如：22-35岁通勤打工人、租房党" />
              </div>
              <div class="p-field full">
                <label>核心卖点 / USP</label>
                <textarea
                  v-model="productForm.selling_points"
                  rows="2"
                  placeholder="例如：仅重450g、15Bar高压萃取油脂绵密、兼容咖啡粉与胶囊、USB-C充电续航20杯"
                ></textarea>
              </div>
              <div class="p-field full">
                <label>买家/竞品评论痛点（可选）</label>
                <textarea
                  v-model="productForm.buyer_pain_points"
                  rows="2"
                  placeholder="例如：传统咖啡机太占地、清洗麻烦、外卖咖啡太贵且品质不稳定"
                ></textarea>
              </div>
            </div>

            <div class="product-submit-row">
              <button
                type="button"
                class="btn btn-primary"
                :disabled="!productForm.name.trim() || loading"
                @click="handleStart"
              >
                <span>{{ loading ? '多智能体分析中...' : '启动商品洞察与爆款策划' }}</span>
                <svg v-if="!loading" width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                  <path d="M5 12h14m-6-6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/>
                </svg>
              </button>
            </div>
          </div>

          <!-- 快捷主题模式 -->
          <template v-else>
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
          </template>
        </section>

        <!-- 步骤 1: 商品洞察摘要 + 结构化选题 + 分发渠道选择 -->
        <section v-if="currentStep === 1" class="card">
          <div class="card-head">
            <div>
              <div class="card-title">挑选爆款选题与分发渠道</div>
              <div class="card-subtitle">已由 Product Insight Agent 完成卖点洞察，请选择最契合的标题进入创作</div>
            </div>
          </div>

          <div v-if="loading && displayTopicList.length === 0" class="loading-box">
            <div class="loading-spinner"></div>
            <p>Product Insight Agent 与 Campaign Planner 正在协作分析商品卖点并生成选题...</p>
          </div>

          <template v-else>
            <!-- 商品洞察摘要卡 -->
            <div v-if="hasProductBrief" class="insight-box">
              <div class="insight-head">
                <span class="insight-title">Product Insight · 商品增长洞察</span>
                <span v-if="productBrief.persona" class="insight-persona">目标人群：{{ productBrief.persona }}</span>
              </div>
              <div v-if="productBrief.summary" class="insight-summary">{{ productBrief.summary }}</div>
              <div class="insight-cols">
                <div v-if="productBrief.usp_list?.length" class="insight-col">
                  <div class="insight-col-title">核心卖点 (USP)</div>
                  <div class="insight-tags">
                    <span v-for="(u, i) in productBrief.usp_list" :key="i" class="insight-tag">{{ u }}</span>
                  </div>
                </div>
                <div v-if="productBrief.pain_points?.length" class="insight-col">
                  <div class="insight-col-title">买家核心痛点</div>
                  <div class="insight-tags">
                    <span v-for="(p, i) in productBrief.pain_points" :key="i" class="insight-tag">{{ p }}</span>
                  </div>
                </div>
              </div>
            </div>

            <!-- 候选选题列表 -->
            <div class="topic-list">
              <div
                v-for="(item, index) in displayTopicList"
                :key="index"
                class="topic-item"
                :class="{ selected: selectedTopic === item.title }"
                @click="selectedTopic = item.title"
              >
                <span class="topic-index">0{{ index + 1 }}</span>
                <div class="topic-body">
                  <div class="topic-text">{{ item.title }}</div>
                  <div v-if="item.angle || item.score || item.reason" class="topic-meta-row">
                    <span v-if="item.angle" class="topic-angle-pill">{{ item.angle }}</span>
                    <span v-if="item.score" class="topic-score-pill">吸睛分 {{ item.score }}</span>
                    <span v-if="item.reason" class="topic-reason">{{ item.reason }}</span>
                  </div>
                </div>
                <span class="topic-check" aria-hidden="true">
                  <svg width="13" height="13" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                    <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </span>
              </div>
            </div>

            <!-- 多平台分发渠道选择 -->
            <div class="channel-picker">
              <span class="channel-picker-label">同步生成渠道：</span>
              <button
                v-for="ch in availableChannels"
                :key="ch.key"
                type="button"
                class="channel-option"
                :class="{ active: targetPlatforms.includes(ch.key) }"
                @click="togglePlatform(ch.key)"
              >
                <span class="channel-check" aria-hidden="true">
                  <svg v-if="targetPlatforms.includes(ch.key)" width="12" height="12" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="3">
                    <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </span>
                <span>{{ ch.label }}</span>
              </button>
            </div>
          </template>

          <div class="btn-group">
            <button
              type="button"
              class="btn btn-primary"
              :disabled="!selectedTopic || loading"
              @click="handleSelectTopic"
            >
              <span>确认选题并开始多平台创作</span>
              <svg width="15" height="15" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <path d="M5 12h14m-6-6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/>
              </svg>
            </button>
            <button type="button" class="btn btn-secondary" @click="handleReset">
              重新输入商品/主题
            </button>
          </div>
        </section>

        <!-- 步骤 2: 合规质检报告 + 多平台文章审稿台 -->
        <section v-if="currentStep === 2" class="card">
          <div class="card-head">
            <div>
              <div class="card-title">人工终审与合规质检</div>
              <div class="card-subtitle">已自动经过《广告法》规则引擎与 LLM 语义质检，确认无误后进入配图生成</div>
            </div>
            <div v-if="activeChannelContent" class="article-meta-bar">
              <span class="word-count-pill">{{ activeChannelContent.length }} 字</span>
              <button type="button" class="btn btn-secondary btn-sm" @click="copyArticle">
                {{ copied ? '✓ 已复制' : '复制当前文案' }}
              </button>
            </div>
          </div>

          <div v-if="loading && activeStageNotice" class="stage-live-banner">
            <div class="loading-spinner-sm"></div>
            <span>{{ activeStageNotice }}</span>
          </div>

          <div v-if="loading && !articleContent" class="loading-box">
            <div class="loading-spinner"></div>
            <p>Copywriter Agent 正在为你流式撰写营销文案...</p>
          </div>

          <template v-else>
            <!-- 合规质检报告卡片 -->
            <ComplianceCard v-if="!loading" :report="complianceReport" />

            <!-- 多渠道切换 Tab -->
            <div v-if="availableContentTabs.length > 1" class="channel-tabs">
              <button
                v-for="tab in availableContentTabs"
                :key="tab.key"
                type="button"
                class="channel-tab"
                :class="{ active: activeChannelTab === tab.key }"
                @click="activeChannelTab = tab.key"
              >
                {{ tab.label }}
              </button>
            </div>

            <div class="article-content">
              {{ activeChannelContent }}
              <span v-if="loading && activeChannelTab === primaryPlatform" class="typing-cursor"></span>
            </div>

            <div class="feedback-section">
              <div class="feedback-header">
                <label for="review-feedback">人工修改意见（驳回重写时可选填）</label>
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
                placeholder="例如：突出便携与性价比卖点，开头更有悬念感，语气更像真实买家分享..."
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
              <div class="card-title">正在并行生成电商营销配图</div>
              <div class="card-subtitle">Visual Director 正在根据商品卖点绘制 3:4 竖版高清配图，预计需要 15–30 秒</div>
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
          <section v-if="imageUrls.length > 0" class="card">
            <div class="card-head">
              <div>
                <div class="card-title">AI 营销配图成品（{{ imageUrls.length }} 张）</div>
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
                    :download="`ecomgrowth_image_${index + 1}.png`"
                    class="overlay-btn"
                    @click.stop
                  >
                    下载
                  </a>
                </div>
              </div>
            </div>
          </section>

          <section class="card">
            <div class="card-head">
              <div>
                <div class="card-title">最终营销文案成品</div>
                <div class="card-subtitle">已通过合规质检，可按渠道切换并一键复制发布</div>
              </div>
              <div class="article-meta-bar">
                <span class="word-count-pill">{{ activeChannelContent.length }} 字</span>
                <button type="button" class="btn btn-primary btn-sm" @click="copyArticle">
                  {{ copied ? '✓ 已复制文案' : '一键复制当前文案' }}
                </button>
              </div>
            </div>

            <ComplianceCard :report="complianceReport" />

            <div v-if="availableContentTabs.length > 1" class="channel-tabs">
              <button
                v-for="tab in availableContentTabs"
                :key="tab.key"
                type="button"
                class="channel-tab"
                :class="{ active: activeChannelTab === tab.key }"
                @click="activeChannelTab = tab.key"
              >
                {{ tab.label }}
              </button>
            </div>

            <div class="article-content">{{ activeChannelContent }}</div>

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

    <ImageLightbox
      :visible="lightboxVisible"
      :images="imageUrls"
      v-model:current-index="lightboxIndex"
      @close="lightboxVisible = false"
    />
  </div>
</template>

<script setup>
import { ref, reactive, computed, onMounted, onUnmounted, watch } from 'vue'
import AuthPage from './components/AuthPage.vue'
import SidebarNav from './components/SidebarNav.vue'
import WorkflowStepper from './components/WorkflowStepper.vue'
import ImageLightbox from './components/ImageLightbox.vue'
import DevConsolePanel from './components/DevConsolePanel.vue'
import ComplianceCard from './components/ComplianceCard.vue'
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

// ============== 预设与常量 ==============
const inspirationTags = ['AI 效率工具', '职场向上管理', 'Python 实战技巧', '极简家居好物', '周末咖啡探店']
const quickFeedbacks = ['突出核心卖点', '语言更口语化', '增加实操对比', '精简篇幅']

const availableChannels = [
  { key: 'xiaohongshu', label: '小红书种草笔记' },
  { key: 'douyin', label: '抖音 60s 口播脚本' },
  { key: 'detail_page', label: '商品详情页卖点' }
]

const productPresets = [
  {
    name: '轻巧便携意式浓缩咖啡机',
    category: '便携小家电',
    price_range: '299-399元',
    target_audience: '22-35岁通勤打工人、租房党、露营爱好者',
    selling_points: '机身仅重450g、15Bar高压萃取油脂绵密、兼容咖啡粉与胶囊、USB-C充电续航20杯、可拆洗防烫设计',
    buyer_pain_points: '传统咖啡机太占桌面、清洗麻烦、每天点外卖咖啡太贵且口味不稳定'
  },
  {
    name: '积雪草舒缓修护精华液',
    category: '护肤美妆',
    price_range: '159-219元',
    target_audience: '换季泛红敏感肌、熬夜暗沉年轻女性',
    selling_points: '4重积雪草精粹+泛醇B5、0酒精0香精温和配方、清爽水感不黏腻、妆前打底不搓泥',
    buyer_pain_points: '换季脸颊泛红刺痛、厚重面霜闷痘、很多精华涂完卡粉搓泥'
  },
  {
    name: '分区支撑人体工学护腰椅',
    category: '办公家居',
    price_range: '699-899元',
    target_audience: '久坐程序员、居家办公人群、备考学生',
    selling_points: '自适应双背动态追腰、透气植绒网布久坐不闷汗、3D联动扶手、135度大角度午休后仰',
    buyer_pain_points: '普通电脑椅久坐腰酸背痛、夏天坐垫闷热出汗、椅背贴合度差'
  }
]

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
  if (newVal) fetchThreadList()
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

const inputMode = ref('product')
const productForm = reactive({
  name: '',
  category: '',
  price_range: '',
  target_audience: '',
  selling_points: '',
  buyer_pain_points: ''
})

function applyPreset(preset) {
  Object.assign(productForm, preset)
}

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

function togglePlatform(key) {
  const idx = targetPlatforms.value.indexOf(key)
  if (idx >= 0) {
    if (targetPlatforms.value.length <= 1) {
      showMessage('请至少保留一个分发渠道', 'info')
      return
    }
    targetPlatforms.value.splice(idx, 1)
  } else {
    targetPlatforms.value.push(key)
  }
}

// ============== 工作流状态 ==============
const currentStep = ref(0)
const loading = ref(false)
const activeStageNotice = ref('')
const message = ref('')
const messageType = ref('info')

const threadId = ref('')
const workflowStatus = ref('')
const interruptInfo = ref(null)

const topicDirection = ref('')
const productBrief = ref({})
const targetPlatforms = ref(['xiaohongshu', 'douyin'])
const generatedTopics = ref([])
const topicCandidates = ref([])
const selectedTopic = ref('')
const articleContent = ref('')
const channelContents = ref({})
const activeChannelTab = ref('xiaohongshu')
const complianceReport = ref({})
const feedback = ref('')
const imageUrls = ref([])
const visualPoints = ref([])
const nodeMetrics = ref([])

const hasProductBrief = computed(() => {
  const b = productBrief.value
  return Boolean(b && (b.summary || b.usp_list?.length || b.pain_points?.length))
})

const displayTopicList = computed(() => {
  if (topicCandidates.value.length > 0) {
    return topicCandidates.value
  }
  return generatedTopics.value.map(t => ({ title: t }))
})

const primaryPlatform = computed(() => targetPlatforms.value[0] || 'xiaohongshu')

const availableContentTabs = computed(() => {
  const labelMap = {
    xiaohongshu: '小红书种草笔记',
    douyin: '抖音 60s 口播脚本',
    detail_page: '商品详情页卖点'
  }
  const contents = channelContents.value || {}
  const keys = Object.keys(contents).filter(k => contents[k])
  if (keys.length === 0) {
    const p = primaryPlatform.value
    return [{ key: p, label: labelMap[p] || p }]
  }
  return keys.map(k => ({ key: k, label: labelMap[k] || k }))
})

const activeChannelContent = computed(() => {
  const contents = channelContents.value || {}
  if (contents[activeChannelTab.value]) {
    return contents[activeChannelTab.value]
  }
  return articleContent.value
})

const stepStatusLabel = computed(() => {
  const labels = {
    1: '等待选题',
    2: '合规审稿',
    3: '生图中',
    4: '已完成'
  }
  return labels[currentStep.value] || '进行中'
})

async function copyArticle() {
  const text = activeChannelContent.value
  if (!text) return
  try {
    await navigator.clipboard.writeText(text)
    copied.value = true
    setTimeout(() => { copied.value = false }, 2000)
  } catch {
    showMessage('复制失败，请手动选中复制', 'error')
  }
}

function appendFeedback(tip) {
  feedback.value = feedback.value ? `${feedback.value}；${tip}` : tip
}

function showMessage(msg, type = 'info') {
  message.value = msg
  messageType.value = type
  setTimeout(() => {
    if (message.value === msg) message.value = ''
  }, 5000)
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

// ============== 工作流核心操作 ==============
async function handleStart() {
  const isProduct = inputMode.value === 'product'
  const direction = isProduct ? productForm.name.trim() : topicDirection.value.trim()
  if (!direction) return

  topicDirection.value = direction
  loading.value = true
  message.value = ''
  generatedTopics.value = []
  topicCandidates.value = []
  productBrief.value = {}
  currentStep.value = 1

  const productPayload = isProduct ? { ...productForm } : {}

  try {
    await streamStartWorkflow(
      direction,
      {
        onInit: (data) => {
          threadId.value = data.thread_id
          addStreamLog('init', data, 'start')
        },
        onStart: (data) => addStreamLog('start', data, 'start'),
        onNodeEnd: (data) => addStreamLog('node_end', data, 'start'),
        onUpdate: (node, output) => {
          addStreamLog('update', { node, output }, 'start')
          if (output.generated_topics?.length) generatedTopics.value = output.generated_topics
          if (output.topic_candidates?.length) topicCandidates.value = output.topic_candidates
          if (output.product_brief) productBrief.value = output.product_brief
          if (output.node_metrics) nodeMetrics.value = output.node_metrics
        },
        onDone: (data) => {
          addStreamLog('done', data, 'start')
          workflowStatus.value = data.status
          interruptInfo.value = data.interrupt_info
          const topicsFromVal = data.values?.generated_topics || []
          const candidatesFromVal = data.values?.topic_candidates || []
          const topicsFromInterrupt = data.interrupt_info?.options || []
          const candidatesFromInterrupt = data.interrupt_info?.topic_candidates || []

          if (topicsFromVal.length) {
            generatedTopics.value = topicsFromVal
          } else if (topicsFromInterrupt.length) {
            generatedTopics.value = topicsFromInterrupt
          }

          if (candidatesFromVal.length) {
            topicCandidates.value = candidatesFromVal
          } else if (candidatesFromInterrupt.length) {
            topicCandidates.value = candidatesFromInterrupt
          }

          if (data.values?.product_brief) productBrief.value = data.values.product_brief
          if (data.values?.node_metrics) nodeMetrics.value = data.values.node_metrics
          loading.value = false
          showMessage('商品洞察与爆款选题已生成，请选择继续', 'success')
          fetchThreadList()
        },
        onError: (errorMsg) => {
          addStreamLog('error', { message: errorMsg }, 'start')
          loading.value = false
          currentStep.value = 0
          showMessage(`启动失败: ${errorMsg}`, 'error')
        }
      },
      'updates',
      { productInfo: productPayload, targetPlatforms: targetPlatforms.value }
    )
  } catch (error) {
    loading.value = false
    currentStep.value = 0
    showMessage(`启动失败: ${error.message}`, 'error')
  }
}

function buildStreamDraftCallbacks(source, onErrorFallbackStep) {
  let writePass = 0
  return {
    onResume: (data) => addStreamLog('resume', data, source),
    onStart: (data) => addStreamLog('start', data, source),
    onNodeStart: (data) => {
      addStreamLog('node_start', data, source)
      if (data?.node === 'write_draft') {
        writePass += 1
        if (writePass > 1) {
          articleContent.value = ''
          activeStageNotice.value = `触发合规 Reflection 自动反思（第 ${writePass - 1} 次），AI 正在重写违规片段...`
        } else {
          activeStageNotice.value = 'Copywriter Agent 正在流式撰写主推文案与多渠道内容...'
        }
      } else if (data?.node === 'compliance_critic') {
        activeStageNotice.value = 'Compliance Critic Agent 正在执行《广告法》规则校验与质量打分...'
      }
    },
    onNodeEnd: (data) => addStreamLog('node_end', data, source),
    onLlmStart: (data) => addStreamLog('llm_start', data, source),
    onLlmToken: (content) => {
      articleContent.value += content
      const p = primaryPlatform.value
      channelContents.value = { ...channelContents.value, [p]: articleContent.value }
      addStreamLog('llm_token', content, source)
    },
    onLlmEnd: (data) => addStreamLog('llm_end', data, source),
    onDone: (data) => {
      addStreamLog('done', data, source)
      workflowStatus.value = data.status
      interruptInfo.value = data.interrupt_info
      const vals = data.values || {}
      const p = primaryPlatform.value
      if (vals.article_content) articleContent.value = vals.article_content
      if (vals.channel_contents && Object.keys(vals.channel_contents).length > 0) {
        channelContents.value = vals.channel_contents
      } else if (articleContent.value) {
        channelContents.value = { [p]: articleContent.value }
      }
      complianceReport.value = vals.compliance_report || {}
      if (vals.node_metrics) nodeMetrics.value = vals.node_metrics
      const firstKey = Object.keys(channelContents.value)[0] || p
      activeChannelTab.value = firstKey
      activeStageNotice.value = ''
      loading.value = false
      showMessage(
        source === 'reject' ? '文章已按意见重写并通过质检' : '多平台文案与合规质检已完成，请终审',
        'success'
      )
    },
    onError: (errorMsg) => {
      addStreamLog('error', { message: errorMsg }, source)
      activeStageNotice.value = ''
      loading.value = false
      if (onErrorFallbackStep !== null) currentStep.value = onErrorFallbackStep
      showMessage(`操作失败: ${errorMsg}`, 'error')
    }
  }
}

async function handleSelectTopic() {
  if (!selectedTopic.value) return
  loading.value = true
  currentStep.value = 2
  articleContent.value = ''
  channelContents.value = {}
  complianceReport.value = {}
  activeChannelTab.value = primaryPlatform.value
  activeStageNotice.value = 'Copywriter Agent 正在流式撰写主推文案...'

  try {
    await streamSelectTopic(
      threadId.value,
      selectedTopic.value,
      buildStreamDraftCallbacks('select_topic', 1),
      targetPlatforms.value
    )
  } catch (error) {
    loading.value = false
    activeStageNotice.value = ''
    currentStep.value = 1
    showMessage(`操作失败: ${error.message}`, 'error')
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
        if (output.visual_points) visualPoints.value = output.visual_points
        if (output.image_urls) imageUrls.value = output.image_urls
        if (output.node_metrics) nodeMetrics.value = output.node_metrics
      },
      onDone: (data) => {
        addStreamLog('done', data, 'approve')
        workflowStatus.value = data.status
        if (data.is_completed) {
          articleContent.value = data.values?.article_content || articleContent.value
          imageUrls.value = data.values?.image_urls || []
          visualPoints.value = data.values?.visual_points || []
          if (data.values?.node_metrics) nodeMetrics.value = data.values.node_metrics
          currentStep.value = 4
          showMessage('全部营销文案与配图已生成完毕！', 'success')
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
  channelContents.value = {}
  complianceReport.value = {}
  activeChannelTab.value = 'xiaohongshu'
  const currentFeedback = feedback.value
  feedback.value = ''
  activeStageNotice.value = '正在根据人工审稿意见重新撰写...'

  try {
    await streamRejectArticle(
      threadId.value,
      currentFeedback,
      buildStreamDraftCallbacks('reject', null)
    )
  } catch (error) {
    loading.value = false
    activeStageNotice.value = ''
    showMessage(`操作失败: ${error.message}`, 'error')
  }
}

function handleReset() {
  currentStep.value = 0
  threadId.value = ''
  workflowStatus.value = ''
  interruptInfo.value = null
  topicDirection.value = ''
  productBrief.value = {}
  generatedTopics.value = []
  topicCandidates.value = []
  selectedTopic.value = ''
  articleContent.value = ''
  channelContents.value = {}
  activeChannelTab.value = 'xiaohongshu'
  complianceReport.value = {}
  feedback.value = ''
  imageUrls.value = []
  visualPoints.value = []
  nodeMetrics.value = []
  message.value = ''
  activeStageNotice.value = ''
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
    productBrief.value = values.product_brief || {}
    targetPlatforms.value = values.target_platforms || ['xiaohongshu']
    generatedTopics.value = values.generated_topics || []
    topicCandidates.value = values.topic_candidates || []
    selectedTopic.value = values.selected_topic || ''
    articleContent.value = values.article_content || ''
    channelContents.value = values.channel_contents || (values.article_content ? { [targetPlatforms.value[0] || 'xiaohongshu']: values.article_content } : {})
    activeChannelTab.value = Object.keys(channelContents.value)[0] || targetPlatforms.value[0] || 'xiaohongshu'
    complianceReport.value = values.compliance_report || {}
    imageUrls.value = values.image_urls || []
    visualPoints.value = values.visual_points || []
    feedback.value = ''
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
    if (targetThreadId === threadId.value) handleReset()
    await fetchThreadList()
    showMessage('删除成功', 'success')
  } catch (error) {
    showMessage(`删除失败: ${error.response?.data?.detail || error.message}`, 'error')
  }
}
</script>
