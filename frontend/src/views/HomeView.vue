<template>
  <div class="container">
    <h1 class="title">Batch Generator</h1>
    
    <div class="form-section">
      <div class="form-group">
        <label for="prompt" class="form-label">提示词 (JSON格式)</label>
        <div class="tooltip">
          <textarea 
            id="prompt" 
            v-model="prompt" 
            placeholder='[{"prompt": "a beautiful landscape with mountains and river", "count": 2, "name": "landscape"}]' 
            class="form-textarea" 
            :disabled="store.isGenerating"
          ></textarea>
          <div class="tooltip-text">
            JSON格式示例: [{"prompt": "a beautiful landscape", "count": 2, "name": "landscape"}, {"prompt": "a cute cat", "count": 3, "name": "cat"}]
            <br>name属性可选，用于指定生成图片的名称前缀
          </div>
        </div>
      </div>
      
      <div class="form-row">
        <div class="form-group">
          <label for="width" class="form-label">图片宽度</label>
          <input 
            type="number" 
            id="width" 
            v-model.number="width" 
            min="512" 
            max="2048" 
            step="64"
            class="form-input" 
            :disabled="store.isGenerating"
          >
        </div>
        <div class="form-group">
          <label for="height" class="form-label">图片高度</label>
          <input 
            type="number" 
            id="height" 
            v-model.number="height" 
            min="512" 
            max="2048" 
            step="64"
            class="form-input" 
            :disabled="store.isGenerating"
          >
        </div>
      </div>
      
      <div class="form-actions">
        <button 
          id="generate-btn"
          @click="generate"
          :disabled="store.isGenerating || !isValidPrompt"
          class="btn btn-primary"
        >
          {{ store.isGenerating ? '生成中...' : '生成图片' }}
        </button>
        <button 
          @click="clearAll"
          :disabled="store.isGenerating"
          class="btn btn-secondary"
        >
          清除
        </button>
      </div>
    </div>
    
    <div v-if="isAsyncGeneration" class="status status-info" role="info">
      <div class="status-icon">📋</div>
      <div class="status-content">
        <div>{{ store.error }}</div>
        <div v-if="store.requestId" class="status-detail">请求ID: {{ store.requestId }}</div>
        <div class="status-actions">
          <button 
            @click="router.push('/history')" 
            class="btn btn-primary btn-small"
          >
            查看历史记录
          </button>
        </div>
      </div>
    </div>
    <div v-else-if="store.error" class="status status-error" role="alert">
      <div class="status-icon">⚠️</div>
      <div class="status-content">{{ store.error }}</div>
    </div>
    <div v-else-if="store.isGenerating" class="status status-processing" role="status">
      <div class="status-icon">⏳</div>
      <div class="status-content">正在生成图片...</div>
      <!-- 进度条 -->
      <div class="progress-container">
        <div class="progress-bar-wrapper">
          <div class="progress-bar" :style="{ width: `${store.progress}%` }"></div>
          <div class="progress-text">{{ store.progress }}%</div>
        </div>
      </div>
    </div>
    <div v-else-if="store.hasResults" class="status status-success" role="status">
      <div class="status-icon">✅</div>
      <div class="status-content">
        <div>成功生成 {{ store.results.length }} 张图片</div>
        <div v-if="store.requestId" class="status-detail">请求ID: {{ store.requestId }}</div>
        <div class="status-detail">生成时间: {{ generationTime }}</div>
        <div class="status-detail">图片尺寸: {{ width }}x{{ height }}</div>
        <div class="status-actions">
          <button 
            @click="router.push('/history')" 
            class="btn btn-primary btn-small"
          >
            查看历史记录
          </button>
        </div>
      </div>
    </div>
    
    <div class="results" v-if="store.hasResults">
      <div class="results-header">
        <h2 class="results-title">生成结果</h2>
        <div class="results-info">
          <span class="results-count">{{ store.results.length }} 张图片</span>
          <span class="results-size">{{ width }}x{{ height }}</span>
        </div>
      </div>
      
      <div class="results-grid">
        <div class="result-item" v-for="(result, index) in store.results" :key="index">
          <div class="result-item-content">
            <div class="result-header">
              <h3 class="result-title">图片 {{ index + 1 }}</h3>
              <div class="result-actions">
                <span class="result-filename">{{ result.filename }}</span>
                <button 
                  @click="downloadImage(result)" 
                  class="btn btn-download"
                  title="下载图片"
                >
                  ↓
                </button>
              </div>
            </div>
            <div class="result-image-container">
              <img 
                :src="result.url" 
                :alt="`Generated image ${index + 1}`"
                class="result-image"
                loading="lazy"
                @click="openImageModal(index)"
                style="cursor: pointer;"
              >
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 图片放大模态框 -->
    <div 
      v-if="isModalOpen" 
      class="image-modal-overlay"
      @click="closeImageModal"
    >
      <div class="image-modal-content" @click.stop>
        <!-- 关闭按钮 -->
        <button class="modal-close-btn" @click="closeImageModal">
          ×
        </button>
        
        <!-- 图片导航 -->
        <button 
          class="modal-nav-btn modal-nav-left"
          @click="navigateImage(-1)"
          :disabled="currentImageIndex === 0"
        >
          ←
        </button>
        
        <!-- 图片显示区域 -->
        <div class="modal-image-container">
          <img 
            :src="currentImage?.url || ''" 
            :alt="`Generated image ${currentImageIndex + 1}`"
            class="modal-image"
          >
          <div class="modal-image-info">
            {{ currentImageIndex + 1 }} / {{ store.results.length }}
          </div>
        </div>
        
        <!-- 图片导航 -->
        <button 
          class="modal-nav-btn modal-nav-right"
          @click="navigateImage(1)"
          :disabled="currentImageIndex === store.results.length - 1"
        >
          →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, watch } from 'vue'
import { useGeneratorStore } from '../stores/generator'
import { useRouter } from 'vue-router'

// 初始化store
const store = useGeneratorStore()
const router = useRouter() // 初始化router实例

// 响应式状态
const prompt = ref('[{"prompt": "a beautiful landscape with mountains and river", "count": 2}]')
const width = ref(1024)
const height = ref(1024)
const generationStartTime = ref(0)
const generationTime = ref('')

// 判断是否为异步生成状态
const isAsyncGeneration = computed(() => {
  return store.error && store.error.includes('已提交') && store.requestId
})

// 图片模态框相关状态
const isModalOpen = ref(false)
const currentImageIndex = ref(0)

// 计算当前显示的图片
const currentImage = computed(() => {
  // 确保索引有效且store.results不为空
  if (store.results.length > 0 && currentImageIndex.value >= 0 && currentImageIndex.value < store.results.length) {
    return store.results[currentImageIndex.value]
  }
  // 返回默认值，避免undefined
  return { url: '', filename: '', path: '' }
})

// 计算属性
const isValidPrompt = computed(() => {
  if (!prompt.value.trim()) return false
  
  try {
    const prompts = JSON.parse(prompt.value)
    if (!Array.isArray(prompts)) return false
    
    for (const p of prompts) {
      if (!p.prompt || typeof p.prompt !== 'string' || !p.count || typeof p.count !== 'number' || p.count <= 0) {
        return false
      }
    }
    
    return true
  } catch (e) {
    return false
  }
})

// 方法
const generate = () => {
  if (isValidPrompt.value && !store.isGenerating) {
    // 记录生成开始时间
    generationStartTime.value = Date.now()
    generationTime.value = ''
    
    // 调用生成方法
    const prompts = JSON.parse(prompt.value)
    store.generateImages(prompts, width.value, height.value)
  }
}

const downloadImage = (result: any) => {
  // 创建一个临时链接来下载图片
  const link = document.createElement('a')
  link.href = result.url
  link.download = result.filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

const clearAll = () => {
  prompt.value = ''
  width.value = 1024
  height.value = 1024
  generationTime.value = ''
  store.clearResults()
}

// 打开图片模态框
const openImageModal = (index: number) => {
  currentImageIndex.value = index
  isModalOpen.value = true
  // 禁止背景滚动
  document.body.style.overflow = 'hidden'
}

// 关闭图片模态框
const closeImageModal = () => {
  isModalOpen.value = false
  // 恢复背景滚动
  document.body.style.overflow = 'auto'
}

// 图片导航
const navigateImage = (direction: number) => {
  const newIndex = currentImageIndex.value + direction
  if (newIndex >= 0 && newIndex < store.results.length) {
    currentImageIndex.value = newIndex
  }
}

// 监听生成状态变化，更新生成时间
watch(() => store.isGenerating, (newValue) => {
  if (!newValue && store.hasResults) {
    // 生成完成，计算生成时间
    const endTime = Date.now()
    const duration = endTime - generationStartTime.value
    const seconds = Math.round(duration / 1000)
    generationTime.value = `${seconds} 秒`
  }
})
</script>

<style scoped>
.container {
  max-width: 800px;
  margin: 0 auto;
  background-color: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  width: 100%;
  box-sizing: border-box;
}

/* 提示框样式 */
.tooltip {
  position: relative;
  display: inline-block;
  width: 100%;
}

.tooltip .tooltip-text {
  visibility: hidden;
  width: 100%;
  background-color: #555;
  color: #fff;
  text-align: center;
  border-radius: 6px;
  padding: 10px;
  position: absolute;
  z-index: 1;
  bottom: 125%;
  left: 0;
  opacity: 0;
  transition: opacity 0.3s;
  font-size: 12px;
  line-height: 1.4;
}

.tooltip:hover .tooltip-text {
  visibility: visible;
  opacity: 1;
}

.tooltip .tooltip-text::after {
  content: "";
  position: absolute;
  top: 100%;
  left: 50%;
  margin-left: -5px;
  border-width: 5px;
  border-style: solid;
  border-color: #555 transparent transparent transparent;
}

.title {
  text-align: center;
  color: #333;
  margin-bottom: 20px;
  font-size: 2rem;
}

.form-section {
  margin-bottom: 20px;
}

.form-group {
  margin-bottom: 20px;
}

.form-label {
  display: block;
  margin-bottom: 8px;
  font-weight: bold;
  color: #555;
  font-size: 1rem;
}

.form-textarea {
  width: 100%;
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  resize: vertical;
  min-height: 120px;
  font-size: 14px;
  font-family: Arial, sans-serif;
  transition: border-color 0.3s ease;
}

.form-textarea:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 2px rgba(76, 175, 80, 0.1);
}

.form-textarea:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.form-row {
  display: flex;
  gap: 16px;
  align-items: end;
  flex-wrap: wrap;
}

.form-input {
  padding: 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  width: 120px;
  font-size: 14px;
  transition: border-color 0.3s ease;
}

.form-input:focus {
  outline: none;
  border-color: #4CAF50;
  box-shadow: 0 0 0 2px rgba(76, 175, 80, 0.1);
}

.form-input:disabled {
  background-color: #f5f5f5;
  cursor: not-allowed;
}

.form-actions {
  display: flex;
  gap: 10px;
}

.btn {
  padding: 12px 24px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 16px;
  font-weight: bold;
  transition: all 0.3s ease;
  text-decoration: none;
  display: inline-block;
  text-align: center;
}

.btn-primary {
  background-color: #4CAF50;
  color: white;
}

.btn-primary:hover:not(:disabled) {
  background-color: #45a049;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.btn-secondary {
  background-color: #6c757d;
  color: white;
}

.btn-secondary:hover:not(:disabled) {
  background-color: #5a6268;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.btn:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.status {
  margin-top: 20px;
  padding: 16px 20px;
  border-radius: 8px;
  font-weight: bold;
  font-size: 14px;
  display: flex;
  align-items: center;
  gap: 12px;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: all 0.3s ease;
}

.status-icon {
  font-size: 20px;
  flex-shrink: 0;
}

.status-content {
  flex: 1;
  line-height: 1.5;
}

.status-success {
  background-color: #d4edda;
  color: #155724;
  border: 2px solid #c3e6cb;
}

.status-error {
  background-color: #f8d7da;
  color: #721c24;
  border: 2px solid #f5c6cb;
  animation: shake 0.5s ease-in-out;
}

.status-processing {
  background-color: #d1ecf1;
  color: #0c5460;
  border: 2px solid #bee5eb;
  animation: pulse 1.5s ease-in-out infinite;
}

.status-info {
  background-color: #e3f2fd;
  color: #1565c0;
  border: 2px solid #bbdefb;
}

.status-actions {
  margin-top: 12px;
  display: flex;
  gap: 8px;
}

.btn-small {
  padding: 8px 16px;
  font-size: 14px;
  height: auto;
  min-width: auto;
}

@keyframes shake {
  0%, 100% {
    transform: translateX(0);
  }
  25% {
    transform: translateX(-5px);
  }
  75% {
    transform: translateX(5px);
  }
}

/* 进度条样式 */
.progress-container {
  margin-top: 16px;
}

.progress-bar-wrapper {
  width: 100%;
  height: 20px;
  background-color: rgba(255, 255, 255, 0.5);
  border-radius: 10px;
  overflow: hidden;
  position: relative;
  box-shadow: inset 0 2px 4px rgba(0, 0, 0, 0.1);
}

.progress-bar {
  height: 100%;
  background: linear-gradient(90deg, #4CAF50 0%, #45a049 100%);
  border-radius: 10px;
  transition: width 0.3s ease-in-out;
  position: relative;
  overflow: hidden;
  animation: progress-animation 1.5s ease-in-out infinite;
}

.progress-bar::after {
  content: '';
  position: absolute;
  top: 0;
  left: 0;
  right: 0;
  bottom: 0;
  background: linear-gradient(90deg, transparent 0%, rgba(255, 255, 255, 0.3) 50%, transparent 100%);
  animation: progress-shine 1.5s ease-in-out infinite;
}

.progress-text {
  position: absolute;
  top: 50%;
  left: 50%;
  transform: translate(-50%, -50%);
  color: white;
  font-weight: bold;
  font-size: 12px;
  text-shadow: 0 1px 2px rgba(0, 0, 0, 0.5);
  z-index: 1;
}

@keyframes progress-animation {
  0% {
    background-position: 0% 0%;
  }
  100% {
    background-position: 100% 0%;
  }
}

@keyframes progress-shine {
  0% {
    transform: translateX(-100%);
  }
  100% {
    transform: translateX(100%);
  }
}

@keyframes pulse {
  0% {
    opacity: 1;
  }
  50% {
    opacity: 0.7;
  }
  100% {
    opacity: 1;
  }
}

.results {
  margin-top: 20px;
}

.result-item {
  margin-bottom: 24px;
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 16px;
  transition: all 0.3s ease;
}

.result-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  border-color: #4CAF50;
}

.result-title {
  font-size: 1.2rem;
  color: #333;
  margin-bottom: 8px;
}

.result-info {
  font-size: 0.9rem;
  color: #666;
  margin-bottom: 12px;
}

.result-image {
  max-width: 100%;
  height: auto;
  border-radius: 4px;
  margin-top: 10px;
  display: block;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
}

/* 详细状态信息 */
.status-detail {
  font-size: 12px;
  opacity: 0.8;
  margin-top: 4px;
}

/* 图片放大模态框样式 */
.image-modal-overlay {
  position: fixed;
  top: 0;
  left: 0;
  width: 100%;
  height: 100%;
  background-color: rgba(0, 0, 0, 0.9);
  display: flex;
  justify-content: center;
  align-items: center;
  z-index: 1000;
  cursor: pointer;
  animation: fadeIn 0.3s ease-out;
}

@keyframes fadeIn {
  from {
    opacity: 0;
  }
  to {
    opacity: 1;
  }
}

.image-modal-content {
  position: relative;
  width: 90%;
  max-width: 800px;
  height: 80%;
  display: flex;
  justify-content: center;
  align-items: center;
  cursor: default;
  animation: slideUp 0.3s ease-out;
}

@keyframes slideUp {
  from {
    transform: translateY(30px);
    opacity: 0;
  }
  to {
    transform: translateY(0);
    opacity: 1;
  }
}

.modal-close-btn {
  position: absolute;
  top: -40px;
  right: 0;
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(255, 255, 255, 0.3);
  color: white;
  font-size: 36px;
  cursor: pointer;
  padding: 0;
  width: 40px;
  height: 40px;
  display: flex;
  justify-content: center;
  align-items: center;
  border-radius: 50%;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
}

.modal-close-btn:hover {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: scale(1.1);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
}

.modal-nav-btn {
  background: rgba(255, 255, 255, 0.1);
  border: 2px solid rgba(255, 255, 255, 0.3);
  color: white;
  font-size: 36px;
  cursor: pointer;
  padding: 10px;
  width: 60px;
  height: 60px;
  display: flex;
  justify-content: center;
  align-items: center;
  border-radius: 50%;
  transition: all 0.3s ease;
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  opacity: 0.7;
}

.modal-nav-btn:hover:not(:disabled) {
  background: rgba(255, 255, 255, 0.2);
  border-color: rgba(255, 255, 255, 0.5);
  transform: scale(1.1);
  box-shadow: 0 6px 16px rgba(0, 0, 0, 0.3);
  opacity: 1;
}

.modal-nav-btn:active:not(:disabled) {
  transform: scale(0.95);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
}

.modal-nav-btn:disabled {
  opacity: 0.3;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.modal-nav-left {
  margin-right: 20px;
  animation: fadeInLeft 0.4s ease-out;
}

.modal-nav-right {
  margin-left: 20px;
  animation: fadeInRight 0.4s ease-out;
}

@keyframes fadeInLeft {
  from {
    transform: translateX(-30px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 0.7;
  }
}

@keyframes fadeInRight {
  from {
    transform: translateX(30px);
    opacity: 0;
  }
  to {
    transform: translateX(0);
    opacity: 0.7;
  }
}

.modal-image-container {
  flex: 1;
  display: flex;
  flex-direction: column;
  justify-content: center;
  align-items: center;
  max-height: 100%;
  overflow: hidden;
  position: relative;
}

.modal-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 8px;
  box-shadow: 0 8px 24px rgba(0, 0, 0, 0.3);
  transition: all 0.3s ease;
  animation: zoomIn 0.5s ease-out;
}

@keyframes zoomIn {
  from {
    transform: scale(0.9);
    opacity: 0;
  }
  to {
    transform: scale(1);
    opacity: 1;
  }
}

.modal-image-info {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 10px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
  backdrop-filter: blur(10px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
  animation: fadeIn 0.5s ease-out 0.2s both;
}

/* 结果区域样式 */
.results-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  padding-bottom: 12px;
  border-bottom: 2px solid #e0e0e0;
}

.results-title {
  font-size: 1.5rem;
  color: #333;
  margin: 0;
}

.results-info {
  display: flex;
  gap: 16px;
  font-size: 0.9rem;
  color: #666;
}

.results-count {
  font-weight: bold;
  color: #4CAF50;
}

.results-batch,
.results-size {
  font-weight: bold;
  color: #2196F3;
}

/* 下载按钮样式 */
.btn-download {
  background-color: #2196F3;
  color: white;
  border: none;
  border-radius: 4px;
  padding: 4px 8px;
  font-size: 12px;
  cursor: pointer;
  transition: all 0.3s ease;
  width: 30px;
  height: 30px;
  display: flex;
  align-items: center;
  justify-content: center;
  margin-left: 8px;
}

.btn-download:hover {
  background-color: #1976D2;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.result-actions {
  display: flex;
  align-items: center;
}

/* 结果网格布局 */
.results-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
  gap: 20px;
  margin-top: 20px;
}

/* 结果项样式 */
.result-item {
  margin: 0;
  padding: 0;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  background-color: white;
  transition: all 0.3s ease;
}

.result-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  transform: translateY(-2px);
}

.result-item-content {
  padding: 12px;
}

.result-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 10px;
}

.result-title {
  font-size: 1rem;
  color: #333;
  margin: 0;
}

.result-filename {
  font-size: 0.8rem;
  color: #666;
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
  max-width: 120px;
}

.result-image-container {
  width: 100%;
  aspect-ratio: 1 / 1;
  overflow: hidden;
  border-radius: 4px;
  background-color: #f5f5f5;
  display: flex;
  align-items: center;
  justify-content: center;
}

.result-image {
  max-width: 100%;
  max-height: 100%;
  object-fit: contain;
  border-radius: 0;
  margin: 0;
  box-shadow: none;
  transition: transform 0.3s ease;
}

.result-item:hover .result-image {
  transform: scale(1.05);
}

/* 响应式设计 */
@media (max-width: 768px) {
  .container {
    padding: 20px;
  }
  
  .form-row {
    flex-direction: column;
    align-items: stretch;
  }
  
  .form-actions {
    margin-top: 16px;
  }
  
  .btn {
    flex: 1;
  }
  
  /* 响应式结果网格 */
  .results-grid {
    grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
    gap: 15px;
  }
  
  /* 响应式结果信息 */
  .results-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 10px;
  }
  
  .results-info {
    flex-direction: column;
    gap: 8px;
  }
  
  /* 响应式结果项 */
  .result-header {
    flex-direction: column;
    align-items: flex-start;
    gap: 4px;
  }
  
  .result-filename {
    max-width: 100%;
    white-space: normal;
    overflow: visible;
    text-overflow: initial;
  }
}
</style>
