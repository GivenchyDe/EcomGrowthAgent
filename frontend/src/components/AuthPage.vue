<template>
  <div class="auth-shell">
    <!-- 左侧：品牌与 AI 工作流展示区 -->
    <aside class="auth-brand">
      <!-- 弥散光晕背景装饰 -->
      <div class="ambient-orb orb-1"></div>
      <div class="ambient-orb orb-2"></div>
      <div class="ambient-grid"></div>

      <div class="brand-inner">
        <!-- 顶部 Logo 与版本徽章 -->
        <header class="brand-header">
          <div class="brand-logo">
            <div class="logo-mark" aria-hidden="true">
              <svg width="22" height="22" viewBox="0 0 24 24" fill="none">
                <path d="M12 2L14.8 8.6L22 9.3L16.5 14L18.2 21L12 17.3L5.8 21L7.5 14L2 9.3L9.2 8.6L12 2Z" fill="currentColor"/>
              </svg>
            </div>
            <span class="logo-text">EcomGrowthAgent</span>
          </div>
          <span class="brand-badge">
            <span class="badge-dot"></span>
            Powered by LangGraph 1.0+
          </span>
        </header>

        <!-- 核心 Slogan -->
        <div class="brand-hero">
          <h1>
            从商品卖点到合规种草，<br />
            多平台营销<span class="hero-accent">一气呵成</span>
          </h1>
          <p class="hero-desc">
            面向电商业务增长的多智能体营销工作台。融合商品痛点洞察、广告法合规自反思（Reflection）、多渠道文案与多模态生图闭环。
          </p>
        </div>

        <!-- 模拟产品流水线预览卡片 -->
        <div class="preview-card">
          <div class="preview-header">
            <div class="preview-dots">
              <span></span><span></span><span></span>
            </div>
            <span class="preview-title">电商营销 Multi-Agent · 实时流水线</span>
            <span class="preview-pill">Multi-Agent</span>
          </div>

          <div class="pipeline-list">
            <div class="pipeline-item done">
              <span class="step-badge">1</span>
              <span class="step-name">商品卖点与痛点洞察</span>
              <span class="step-status">已完成</span>
            </div>
            <div class="pipeline-item done">
              <span class="step-badge">2</span>
              <span class="step-name">多平台文案流式创作</span>
              <span class="step-status">已完成</span>
            </div>
            <div class="pipeline-item running">
              <span class="step-badge">3</span>
              <span class="step-name">广告法合规自反思质检</span>
              <span class="step-status">
                <span class="live-dot"></span>质检中
              </span>
            </div>
            <div class="pipeline-item pending">
              <span class="step-badge">4</span>
              <span class="step-name">3:4 营销配图并行生成</span>
              <span class="step-status">待执行</span>
            </div>
          </div>

          <div class="preview-note">
            <div class="note-title">「便携意式咖啡机 · 3大卖点痛点直击✨」</div>
            <div class="note-tags">
              <span>#小红书种草</span>
              <span>#抖音口播</span>
              <span>#详情页卖点</span>
              <span>#合规质检</span>
            </div>
          </div>
        </div>

        <!-- 底部能力标签 -->
        <footer class="brand-footer">
          <span class="cap-tag">DeepSeek / Qwen</span>
          <span class="cap-tag">Seedream 5.0</span>
          <span class="cap-tag">Compliance Reflection</span>
        </footer>
      </div>
    </aside>

    <!-- 右侧：登录/注册交互区 -->
    <main class="auth-panel">
      <div class="auth-box">
        <!-- 移动端精简头部 -->
        <div class="mobile-brand">
          <div class="logo-mark small" aria-hidden="true">
            <svg width="18" height="18" viewBox="0 0 24 24" fill="none">
              <path d="M12 2L14.8 8.6L22 9.3L16.5 14L18.2 21L12 17.3L5.8 21L7.5 14L2 9.3L9.2 8.6L12 2Z" fill="currentColor"/>
            </svg>
          </div>
          <span class="logo-text">EcomGrowthAgent</span>
        </div>

        <!-- 欢迎标题 -->
        <div class="panel-heading">
          <h2>{{ isLoginMode ? '欢迎回来' : '创建你的账号' }}</h2>
          <p>{{ isLoginMode ? '登录 EcomGrowthAgent，开启电商多平台种草与合规营销' : '几秒钟完成注册，体验多智能体商品内容增长工作台' }}</p>
        </div>

        <!-- 滑动胶囊式 Tab 切换 -->
        <div class="auth-tabs" role="tablist" aria-label="登录或注册">
          <div class="tab-slider" :class="{ 'is-register': !isLoginMode }"></div>
          <button
            type="button"
            role="tab"
            :aria-selected="isLoginMode"
            class="tab-btn"
            :class="{ active: isLoginMode }"
            @click="switchMode(true)"
          >
            登录
          </button>
          <button
            type="button"
            role="tab"
            :aria-selected="!isLoginMode"
            class="tab-btn"
            :class="{ active: !isLoginMode }"
            @click="switchMode(false)"
          >
            注册
          </button>
        </div>

        <!-- 成功提示条 -->
        <transition name="fade-slide">
          <div v-if="successMsg" class="alert alert-success" role="status">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M20 6L9 17l-5-5" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
            <span>{{ successMsg }}</span>
          </div>
        </transition>

        <!-- 错误提示条 -->
        <transition name="fade-slide">
          <div v-if="errorMsg" class="alert alert-error" :key="errorKey" role="alert">
            <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <circle cx="12" cy="12" r="10"/>
              <path d="M12 8v4m0 4h.01" stroke-linecap="round"/>
            </svg>
            <span>{{ errorMsg }}</span>
          </div>
        </transition>

        <!-- 表单 -->
        <form class="auth-form" @submit.prevent="handleSubmit" novalidate>
          <!-- 用户名 -->
          <div class="field">
            <label for="auth-username">用户名</label>
            <div class="input-wrap" :class="{ 'has-error': fieldErrors.username }">
              <span class="input-icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M20 21v-2a4 4 0 0 0-4-4H8a4 4 0 0 0-4 4v2" stroke-linecap="round"/>
                  <circle cx="12" cy="7" r="4"/>
                </svg>
              </span>
              <input
                id="auth-username"
                v-model.trim="form.username"
                type="text"
                autocomplete="username"
                placeholder="请输入用户名（至少 3 个字符）"
                @input="clearFieldError('username')"
              />
            </div>
            <span v-if="fieldErrors.username" class="field-hint error">{{ fieldErrors.username }}</span>
          </div>

          <!-- 密码 -->
          <div class="field">
            <label for="auth-password">密码</label>
            <div class="input-wrap" :class="{ 'has-error': fieldErrors.password }">
              <span class="input-icon" aria-hidden="true">
                <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <rect x="3" y="11" width="18" height="11" rx="2" ry="2"/>
                  <path d="M7 11V7a5 5 0 0 1 10 0v4"/>
                </svg>
              </span>
              <input
                id="auth-password"
                v-model="form.password"
                :type="showPassword ? 'text' : 'password'"
                :autocomplete="isLoginMode ? 'current-password' : 'new-password'"
                placeholder="请输入密码（至少 6 个字符）"
                @input="clearFieldError('password')"
              />
              <button
                type="button"
                class="eye-btn"
                :aria-label="showPassword ? '隐藏密码' : '显示密码'"
                @click="showPassword = !showPassword"
              >
                <svg v-if="!showPassword" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                  <circle cx="12" cy="12" r="3"/>
                </svg>
                <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                  <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" stroke-linecap="round"/>
                  <line x1="1" y1="1" x2="23" y2="23" stroke-linecap="round"/>
                </svg>
              </button>
            </div>
            <span v-if="fieldErrors.password" class="field-hint error">{{ fieldErrors.password }}</span>
          </div>

          <!-- 确认密码（仅注册模式显示） -->
          <transition name="fade-slide">
            <div v-if="!isLoginMode" class="field">
              <label for="auth-confirm-password">确认密码</label>
              <div class="input-wrap" :class="{ 'has-error': fieldErrors.confirmPassword }">
                <span class="input-icon" aria-hidden="true">
                  <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                    <path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/>
                    <path d="M9 12l2 2 4-4" stroke-linecap="round" stroke-linejoin="round"/>
                  </svg>
                </span>
                <input
                  id="auth-confirm-password"
                  v-model="form.confirmPassword"
                  :type="showConfirmPassword ? 'text' : 'password'"
                  autocomplete="new-password"
                  placeholder="请再次输入密码"
                  @input="clearFieldError('confirmPassword')"
                />
                <button
                  type="button"
                  class="eye-btn"
                  :aria-label="showConfirmPassword ? '隐藏确认密码' : '显示确认密码'"
                  @click="showConfirmPassword = !showConfirmPassword"
                >
                  <svg v-if="!showConfirmPassword" width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                    <path d="M1 12s4-8 11-8 11 8 11 8-4 8-11 8-11-8-11-8z"/>
                    <circle cx="12" cy="12" r="3"/>
                  </svg>
                  <svg v-else width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
                    <path d="M17.94 17.94A10.07 10.07 0 0 1 12 20c-7 0-11-8-11-8a18.45 18.45 0 0 1 5.06-5.94M9.9 4.24A9.12 9.12 0 0 1 12 4c7 0 11 8 11 8a18.5 18.5 0 0 1-2.16 3.19m-6.72-1.07a3 3 0 1 1-4.24-4.24" stroke-linecap="round"/>
                    <line x1="1" y1="1" x2="23" y2="23" stroke-linecap="round"/>
                  </svg>
                </button>
              </div>
              <span v-if="fieldErrors.confirmPassword" class="field-hint error">{{ fieldErrors.confirmPassword }}</span>
            </div>
          </transition>

          <!-- 主提交按钮 -->
          <button type="submit" class="submit-btn" :disabled="loading">
            <span v-if="loading" class="btn-spinner" aria-hidden="true"></span>
            <span>{{ loading ? (isLoginMode ? '登录中...' : '注册中...') : (isLoginMode ? '立即登录' : '立即注册') }}</span>
            <svg v-if="!loading" class="btn-arrow" width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
              <path d="M5 12h14m-6-6l6 6-6 6" stroke-linecap="round" stroke-linejoin="round"/>
            </svg>
          </button>
        </form>

        <p class="panel-footer">© EcomGrowthAgent · 电商增长与合规营销 Multi-Agent 工作台</p>
      </div>
    </main>
  </div>
</template>

<script setup>
import { ref, reactive } from 'vue'
import { login, register, getCurrentUser } from '../api.js'

const emit = defineEmits(['auth-success'])

const isLoginMode = ref(true)
const loading = ref(false)
const showPassword = ref(false)
const showConfirmPassword = ref(false)
const errorMsg = ref('')
const errorKey = ref(0)
const successMsg = ref('')

const form = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

const fieldErrors = reactive({
  username: '',
  password: '',
  confirmPassword: ''
})

function clearFieldError(field) {
  fieldErrors[field] = ''
  if (errorMsg.value) errorMsg.value = ''
}

function clearAllErrors() {
  fieldErrors.username = ''
  fieldErrors.password = ''
  fieldErrors.confirmPassword = ''
  errorMsg.value = ''
}

function switchMode(toLogin) {
  if (isLoginMode.value === toLogin) return
  isLoginMode.value = toLogin
  clearAllErrors()
  successMsg.value = ''
  form.password = ''
  form.confirmPassword = ''
  showPassword.value = false
  showConfirmPassword.value = false
}

function validateForm() {
  clearAllErrors()
  let valid = true

  if (!form.username || form.username.length < 3) {
    fieldErrors.username = '用户名至少需要 3 个字符'
    valid = false
  } else if (form.username.length > 50) {
    fieldErrors.username = '用户名不能超过 50 个字符'
    valid = false
  }

  if (!form.password || form.password.length < 6) {
    fieldErrors.password = '密码至少需要 6 个字符'
    valid = false
  }

  if (!isLoginMode.value) {
    if (!form.confirmPassword) {
      fieldErrors.confirmPassword = '请再次输入密码以确认'
      valid = false
    } else if (form.password !== form.confirmPassword) {
      fieldErrors.confirmPassword = '两次输入的密码不一致'
      valid = false
    }
  }

  return valid
}

async function handleSubmit() {
  successMsg.value = ''
  if (!validateForm()) return

  loading.value = true
  try {
    if (isLoginMode.value) {
      await login(form.username, form.password)
      const user = await getCurrentUser()
      form.username = ''
      form.password = ''
      emit('auth-success', user)
    } else {
      const registeredUsername = form.username
      await register(registeredUsername, form.password)
      // 注册成功后保留用户名，平滑切回登录 Tab 并给出清晰提示
      isLoginMode.value = true
      form.username = registeredUsername
      form.password = ''
      form.confirmPassword = ''
      showPassword.value = false
      showConfirmPassword.value = false
      successMsg.value = '注册成功，请输入密码直接登录'
    }
  } catch (e) {
    errorMsg.value = e.response?.data?.detail || e.message || '操作失败，请稍后重试'
    errorKey.value += 1
  } finally {
    loading.value = false
  }
}
</script>

<style scoped>
.auth-shell {
  min-height: 100vh;
  display: grid;
  grid-template-columns: 55% 45%;
  background: #ffffff;
  font-family: 'Inter', 'PingFang SC', 'Microsoft YaHei', -apple-system, BlinkMacSystemFont, sans-serif;
  color: #18181b;
}

/* ========== 左侧品牌展示区 ========== */
.auth-brand {
  position: relative;
  background: #faf7f5;
  border-right: 1px solid #f0e8e4;
  overflow: hidden;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 48px 56px;
}

.ambient-orb {
  position: absolute;
  border-radius: 50%;
  filter: blur(72px);
  pointer-events: none;
  animation: orbFloat 12s ease-in-out infinite alternate;
}

.orb-1 {
  width: 420px;
  height: 420px;
  background: radial-gradient(circle, rgba(255, 36, 66, 0.16) 0%, rgba(255, 90, 110, 0) 72%);
  top: -120px;
  left: -80px;
}

.orb-2 {
  width: 380px;
  height: 380px;
  background: radial-gradient(circle, rgba(255, 145, 77, 0.16) 0%, rgba(255, 145, 77, 0) 72%);
  bottom: -110px;
  right: -60px;
  animation-delay: -5s;
}

.ambient-grid {
  position: absolute;
  inset: 0;
  background-image: radial-gradient(rgba(24, 24, 27, 0.06) 1px, transparent 1px);
  background-size: 24px 24px;
  mask-image: linear-gradient(180deg, rgba(0, 0, 0, 0.65) 0%, rgba(0, 0, 0, 0.15) 100%);
  pointer-events: none;
}

@keyframes orbFloat {
  0% { transform: translate(0, 0) scale(1); }
  100% { transform: translate(20px, 16px) scale(1.06); }
}

.brand-inner {
  position: relative;
  z-index: 1;
  width: 100%;
  max-width: 520px;
  display: flex;
  flex-direction: column;
  gap: 32px;
  animation: fadeUp 0.6s cubic-bezier(0.16, 1, 0.3, 1) both;
}

.brand-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  flex-wrap: wrap;
}

.brand-logo {
  display: flex;
  align-items: center;
  gap: 10px;
}

.logo-mark {
  width: 38px;
  height: 38px;
  border-radius: 11px;
  background: linear-gradient(135deg, #ff2442 0%, #ff5a6e 100%);
  color: #ffffff;
  display: flex;
  align-items: center;
  justify-content: center;
  box-shadow: 0 8px 20px rgba(255, 36, 66, 0.28);
}

.logo-mark.small {
  width: 32px;
  height: 32px;
  border-radius: 9px;
}

.logo-text {
  font-size: 19px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #18181b;
}

.brand-badge {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 5px 12px;
  border-radius: 9999px;
  background: rgba(255, 255, 255, 0.85);
  border: 1px solid #ede4e0;
  font-size: 12px;
  font-weight: 500;
  color: #52525b;
  backdrop-filter: blur(8px);
}

.badge-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ff2442;
  box-shadow: 0 0 0 3px rgba(255, 36, 66, 0.16);
}

.brand-hero h1 {
  font-size: 36px;
  line-height: 1.28;
  font-weight: 700;
  letter-spacing: -0.025em;
  color: #18181b;
  margin-bottom: 14px;
}

.hero-accent {
  background: linear-gradient(135deg, #ff2442 0%, #ff6b4a 100%);
  -webkit-background-clip: text;
  background-clip: text;
  color: transparent;
}

.hero-desc {
  font-size: 14.5px;
  line-height: 1.7;
  color: #52525b;
}

/* 流水线预览卡 */
.preview-card {
  background: rgba(255, 255, 255, 0.82);
  border: 1px solid rgba(255, 255, 255, 0.95);
  border-radius: 20px;
  padding: 20px 22px;
  box-shadow:
    0 20px 48px rgba(24, 24, 27, 0.06),
    0 2px 8px rgba(255, 36, 66, 0.04);
  backdrop-filter: blur(14px);
}

.preview-header {
  display: flex;
  align-items: center;
  gap: 10px;
  margin-bottom: 16px;
  padding-bottom: 12px;
  border-bottom: 1px solid #f4f0ed;
}

.preview-dots {
  display: flex;
  gap: 5px;
}

.preview-dots span {
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: #e4e4e7;
}

.preview-dots span:first-child { background: #fda4af; }
.preview-dots span:nth-child(2) { background: #fcd34d; }
.preview-dots span:nth-child(3) { background: #86efac; }

.preview-title {
  font-size: 12.5px;
  font-weight: 600;
  color: #3f3f46;
  flex: 1;
}

.preview-pill {
  font-size: 11px;
  font-weight: 600;
  color: #ff2442;
  background: #fff1f2;
  padding: 2px 8px;
  border-radius: 9999px;
}

.pipeline-list {
  display: flex;
  flex-direction: column;
  gap: 9px;
  margin-bottom: 16px;
}

.pipeline-item {
  display: flex;
  align-items: center;
  gap: 10px;
  padding: 9px 12px;
  border-radius: 11px;
  background: #fafafa;
  border: 1px solid #f1f1f4;
  font-size: 13px;
}

.pipeline-item.running {
  background: #fff5f6;
  border-color: #ffd6dc;
}

.step-badge {
  width: 22px;
  height: 22px;
  border-radius: 50%;
  display: flex;
  align-items: center;
  justify-content: center;
  font-size: 11px;
  font-weight: 700;
  flex-shrink: 0;
}

.pipeline-item.done .step-badge {
  background: #dcfce7;
  color: #15803d;
}

.pipeline-item.running .step-badge {
  background: #ff2442;
  color: #ffffff;
}

.pipeline-item.pending .step-badge {
  background: #e4e4e7;
  color: #71717a;
}

.step-name {
  flex: 1;
  font-weight: 500;
  color: #27272a;
}

.pipeline-item.pending .step-name {
  color: #71717a;
}

.step-status {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  font-size: 12px;
  font-weight: 500;
}

.pipeline-item.done .step-status { color: #16a34a; }
.pipeline-item.running .step-status { color: #ff2442; }
.pipeline-item.pending .step-status { color: #a1a1aa; }

.live-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: #ff2442;
  animation: livePulse 1.4s ease-in-out infinite;
}

@keyframes livePulse {
  0%, 100% { opacity: 1; transform: scale(1); }
  50% { opacity: 0.4; transform: scale(0.75); }
}

.preview-note {
  padding: 12px 14px;
  border-radius: 12px;
  background: linear-gradient(135deg, #fff8f8 0%, #fffaf5 100%);
  border: 1px dashed #fecdd3;
}

.note-title {
  font-size: 13px;
  font-weight: 600;
  color: #18181b;
  margin-bottom: 8px;
}

.note-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}

.note-tags span {
  font-size: 11.5px;
  color: #e11d48;
  background: #ffffff;
  border: 1px solid #ffe4e6;
  padding: 2px 8px;
  border-radius: 9999px;
}

.brand-footer {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
}

.cap-tag {
  font-size: 12px;
  color: #52525b;
  background: rgba(255, 255, 255, 0.72);
  border: 1px solid #ebe3df;
  padding: 5px 11px;
  border-radius: 9999px;
}

/* ========== 右侧表单区 ========== */
.auth-panel {
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 40px 32px;
  background: #ffffff;
}

.auth-box {
  width: 100%;
  max-width: 390px;
  animation: fadeUp 0.55s cubic-bezier(0.16, 1, 0.3, 1) 0.08s both;
}

.mobile-brand {
  display: none;
  align-items: center;
  justify-content: center;
  gap: 10px;
  margin-bottom: 24px;
}

.panel-heading {
  margin-bottom: 24px;
}

.panel-heading h2 {
  font-size: 26px;
  font-weight: 700;
  letter-spacing: -0.02em;
  color: #18181b;
  margin-bottom: 6px;
}

.panel-heading p {
  font-size: 14px;
  color: #71717a;
}

/* 滑动胶囊 Tab */
.auth-tabs {
  position: relative;
  display: grid;
  grid-template-columns: 1fr 1fr;
  padding: 4px;
  background: #f4f4f5;
  border-radius: 12px;
  margin-bottom: 22px;
}

.tab-slider {
  position: absolute;
  top: 4px;
  left: 4px;
  width: calc(50% - 4px);
  height: calc(100% - 8px);
  background: #ffffff;
  border-radius: 9px;
  box-shadow: 0 2px 6px rgba(24, 24, 27, 0.08);
  transition: transform 0.25s cubic-bezier(0.22, 1, 0.36, 1);
}

.tab-slider.is-register {
  transform: translateX(100%);
}

.tab-btn {
  position: relative;
  z-index: 1;
  border: none;
  background: transparent;
  padding: 9px 0;
  font-size: 14px;
  font-weight: 600;
  color: #71717a;
  cursor: pointer;
  transition: color 0.2s;
}

.tab-btn.active {
  color: #18181b;
}

/* 提示条 */
.alert {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 11px 14px;
  border-radius: 10px;
  font-size: 13px;
  font-weight: 500;
  margin-bottom: 18px;
}

.alert svg {
  flex-shrink: 0;
}

.alert-error {
  background: #fff1f2;
  border: 1px solid #fecdd3;
  color: #be123c;
  animation: shake 0.35s ease;
}

.alert-success {
  background: #f0fdf4;
  border: 1px solid #bbf7d0;
  color: #15803d;
}

@keyframes shake {
  0%, 100% { transform: translateX(0); }
  25% { transform: translateX(-5px); }
  50% { transform: translateX(4px); }
  75% { transform: translateX(-3px); }
}

/* 表单字段 */
.auth-form {
  display: flex;
  flex-direction: column;
  gap: 18px;
}

.field {
  display: flex;
  flex-direction: column;
  gap: 7px;
}

.field label {
  font-size: 13.5px;
  font-weight: 600;
  color: #27272a;
}

.input-wrap {
  position: relative;
  display: flex;
  align-items: center;
  border: 1.5px solid #e4e4e7;
  border-radius: 12px;
  background: #ffffff;
  transition: border-color 0.2s, box-shadow 0.2s;
}

.input-wrap:hover {
  border-color: #d4d4d8;
}

.input-wrap:focus-within {
  border-color: #ff2442;
  box-shadow: 0 0 0 4px rgba(255, 36, 66, 0.11);
}

.input-wrap.has-error {
  border-color: #e11d48;
  box-shadow: 0 0 0 3px rgba(225, 29, 72, 0.1);
}

.input-icon {
  display: flex;
  align-items: center;
  justify-content: center;
  padding-left: 14px;
  color: #a1a1aa;
  transition: color 0.2s;
}

.input-wrap:focus-within .input-icon {
  color: #ff2442;
}

.input-wrap input {
  width: 100%;
  border: none;
  outline: none;
  background: transparent;
  padding: 12px 14px 12px 10px;
  font-size: 14px;
  color: #18181b;
}

.input-wrap input::placeholder {
  color: #a1a1aa;
}

.eye-btn {
  border: none;
  background: transparent;
  color: #a1a1aa;
  padding: 0 13px 0 6px;
  cursor: pointer;
  display: flex;
  align-items: center;
  justify-content: center;
  transition: color 0.2s;
}

.eye-btn:hover {
  color: #52525b;
}

.field-hint.error {
  font-size: 12px;
  color: #e11d48;
}

/* 提交按钮 */
.submit-btn {
  margin-top: 6px;
  width: 100%;
  height: 46px;
  border: none;
  border-radius: 12px;
  background: linear-gradient(135deg, #ff2442 0%, #ff5a6e 100%);
  color: #ffffff;
  font-size: 15px;
  font-weight: 600;
  cursor: pointer;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  box-shadow: 0 10px 24px rgba(255, 36, 66, 0.24);
  transition: transform 0.18s ease, box-shadow 0.18s ease, opacity 0.2s;
}

.submit-btn:hover:not(:disabled) {
  transform: translateY(-1px);
  box-shadow: 0 14px 28px rgba(255, 36, 66, 0.32);
}

.submit-btn:active:not(:disabled) {
  transform: translateY(0);
}

.submit-btn:disabled {
  opacity: 0.72;
  cursor: not-allowed;
}

.btn-arrow {
  transition: transform 0.2s ease;
}

.submit-btn:hover:not(:disabled) .btn-arrow {
  transform: translateX(3px);
}

.btn-spinner {
  width: 16px;
  height: 16px;
  border: 2px solid rgba(255, 255, 255, 0.4);
  border-top-color: #ffffff;
  border-radius: 50%;
  animation: spin 0.75s linear infinite;
}

@keyframes spin {
  to { transform: rotate(360deg); }
}

.panel-footer {
  margin-top: 32px;
  text-align: center;
  font-size: 12px;
  color: #a1a1aa;
}

/* 过渡动效 */
@keyframes fadeUp {
  from {
    opacity: 0;
    transform: translateY(14px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
  }
}

.fade-slide-enter-active,
.fade-slide-leave-active {
  transition: opacity 0.22s ease, transform 0.22s ease;
}

.fade-slide-enter-from,
.fade-slide-leave-to {
  opacity: 0;
  transform: translateY(-6px);
}

/* ========== 响应式适配 ========== */
@media (max-width: 900px) {
  .auth-shell {
    grid-template-columns: 1fr;
    background: linear-gradient(180deg, #faf7f5 0%, #ffffff 42%);
  }

  .auth-brand {
    display: none;
  }

  .auth-panel {
    background: transparent;
    padding: 32px 20px;
  }

  .auth-box {
    background: #ffffff;
    padding: 32px 24px;
    border-radius: 20px;
    border: 1px solid #f0e8e4;
    box-shadow: 0 18px 44px rgba(24, 24, 27, 0.06);
  }

  .mobile-brand {
    display: flex;
  }

  .panel-heading {
    text-align: center;
  }
}
</style>
