<template>
  <teleport to="body">
    <transition name="lb-fade">
      <div v-if="visible && currentUrl" class="lightbox-overlay" @click.self="$emit('close')">
        <div class="lightbox-toolbar">
          <span class="lb-counter">配图 {{ currentIndex + 1 }} / {{ images.length }}</span>
          <div class="lb-actions">
            <a
              :href="currentUrl"
              :download="`ecomgrowth_image_${currentIndex + 1}.png`"
              class="lb-btn"
              title="下载原图"
            >
              <svg width="16" height="16" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2">
                <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" stroke-linecap="round"/>
                <polyline points="7 10 12 15 17 10" stroke-linecap="round" stroke-linejoin="round"/>
                <line x1="12" y1="15" x2="12" y2="3" stroke-linecap="round"/>
              </svg>
              <span>下载</span>
            </a>
            <button type="button" class="lb-btn lb-close" title="关闭 (Esc)" @click="$emit('close')">
              <svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
                <line x1="18" y1="6" x2="6" y2="18" stroke-linecap="round"/>
                <line x1="6" y1="6" x2="18" y2="18" stroke-linecap="round"/>
              </svg>
            </button>
          </div>
        </div>

        <button
          v-if="images.length > 1"
          type="button"
          class="lb-nav prev"
          aria-label="上一张"
          @click="prev"
        >
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M15 18l-6-6 6-6" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>

        <div class="lightbox-stage">
          <img :src="currentUrl" :alt="'配图预览 ' + (currentIndex + 1)" />
        </div>

        <button
          v-if="images.length > 1"
          type="button"
          class="lb-nav next"
          aria-label="下一张"
          @click="next"
        >
          <svg width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.2">
            <path d="M9 18l6-6-6-6" stroke-linecap="round" stroke-linejoin="round"/>
          </svg>
        </button>
      </div>
    </transition>
  </teleport>
</template>

<script setup>
import { computed, onMounted, onUnmounted } from 'vue'

const props = defineProps({
  visible: { type: Boolean, default: false },
  images: { type: Array, default: () => [] },
  currentIndex: { type: Number, default: 0 }
})

const emit = defineEmits(['close', 'update:currentIndex'])

const currentUrl = computed(() => props.images[props.currentIndex] || '')

function prev() {
  if (props.images.length <= 1) return
  const nextIdx = (props.currentIndex - 1 + props.images.length) % props.images.length
  emit('update:currentIndex', nextIdx)
}

function next() {
  if (props.images.length <= 1) return
  const nextIdx = (props.currentIndex + 1) % props.images.length
  emit('update:currentIndex', nextIdx)
}

function handleKeydown(e) {
  if (!props.visible) return
  if (e.key === 'Escape') emit('close')
  if (e.key === 'ArrowLeft') prev()
  if (e.key === 'ArrowRight') next()
}

onMounted(() => window.addEventListener('keydown', handleKeydown))
onUnmounted(() => window.removeEventListener('keydown', handleKeydown))
</script>

<style scoped>
.lightbox-overlay {
  position: fixed;
  inset: 0;
  z-index: 1000;
  background: rgba(24, 24, 27, 0.86);
  backdrop-filter: blur(10px);
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 64px 24px 24px;
}

.lightbox-toolbar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 60px;
  padding: 0 24px;
  display: flex;
  align-items: center;
  justify-content: space-between;
  color: #fff;
}

.lb-counter {
  font-size: 14px;
  font-weight: 500;
  color: rgba(255, 255, 255, 0.85);
}

.lb-actions {
  display: flex;
  align-items: center;
  gap: 10px;
}

.lb-btn {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  padding: 7px 14px;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.18);
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  font-size: 13px;
  font-weight: 500;
  text-decoration: none;
  cursor: pointer;
  transition: background 0.18s;
}

.lb-btn:hover {
  background: rgba(255, 255, 255, 0.2);
}

.lb-close {
  padding: 7px 9px;
}

.lightbox-stage {
  max-width: 90vw;
  max-height: 84vh;
  display: flex;
  align-items: center;
  justify-content: center;
}

.lightbox-stage img {
  max-width: 100%;
  max-height: 84vh;
  border-radius: 14px;
  box-shadow: 0 24px 64px rgba(0, 0, 0, 0.45);
  object-fit: contain;
}

.lb-nav {
  position: fixed;
  top: 50%;
  transform: translateY(-50%);
  width: 44px;
  height: 44px;
  border-radius: 50%;
  border: 1px solid rgba(255, 255, 255, 0.2);
  background: rgba(255, 255, 255, 0.12);
  color: #fff;
  display: flex;
  align-items: center;
  justify-content: center;
  cursor: pointer;
  transition: background 0.18s;
}

.lb-nav:hover {
  background: rgba(255, 255, 255, 0.25);
}

.lb-nav.prev { left: 20px; }
.lb-nav.next { right: 20px; }

.lb-fade-enter-active,
.lb-fade-leave-active {
  transition: opacity 0.2s ease;
}

.lb-fade-enter-from,
.lb-fade-leave-to {
  opacity: 0;
}
</style>
