<template>
  <div class="history-container">
    <h1 class="title">历史查询</h1>
    
    <div class="controls">
      <button @click="refreshHistory" :disabled="isLoading" class="btn btn-primary">
        <span v-if="isLoading">⏳</span>
        {{ isLoading ? '加载中...' : '刷新历史' }}
      </button>
      <div class="filter-section">
        <label for="search" class="form-label">搜索:</label>
        <input 
          type="text" 
          id="search" 
          v-model="searchQuery"
          placeholder="输入提示词或ID搜索..."
          class="form-input"
        >
      </div>
    </div>
    
    <!-- 历史记录列表 -->
    <div v-if="isLoading" class="loading-state">
      <div class="loading-spinner"></div>
      <p>正在加载历史记录...</p>
    </div>
    
    <div v-else-if="historyItems.length === 0" class="empty-state">
      <div class="empty-icon">📋</div>
      <p>暂无历史记录</p>
      <p class="empty-hint">生成图片后，历史记录会显示在这里</p>
    </div>
    
    <div v-else class="history-list">
      <div 
        class="history-item" 
        v-for="item in filteredHistory" 
        :key="item.id"
      >
        <div class="history-header">
          <h3 class="history-title">
            生成ID: {{ item.id }}
          </h3>
          <span class="history-date">{{ formatDate(item.created_at) }}</span>
        </div>
        
        <div class="history-content">
          <div class="history-images">
            <div 
              class="image-preview" 
              v-for="(image, index) in item.images" 
              :key="index"
              @click="openImageModal(item.images, index)"
            >
              <div class="image-actions">
                <button 
                  @click.stop="downloadImage(image)" 
                  class="btn btn-download" 
                  title="下载图片"
                >
                  ↓
                </button>
                <button 
                  @click.stop="openImageModal(item.images, index)" 
                  class="btn btn-preview" 
                  title="预览图片"
                >
                  👁️
                </button>
              </div>
              <img 
                :src="image.url" 
                :alt="`Generated image ${index + 1}`"
                class="preview-image"
                loading="lazy"
              >
              <div class="image-index">{{ index + 1 }}</div>
            </div>
          </div>
          
          <div class="history-info">
            <div class="info-item">
              <span class="info-label">提示词:</span>
              <p class="info-value">{{ item.prompt }}</p>
            </div>
            <div class="info-item">
              <span class="info-label">批量数量:</span>
              <span class="info-value">{{ item.batch_size }}</span>
            </div>
            <div class="info-item">
            <span class="info-label">状态:</span>
            <span 
              class="info-value" 
              :style="{ color: getSafeStatusConfig(item.status).color }"
            >
              <span class="status-icon">{{ getSafeStatusConfig(item.status).icon }}</span>
              {{ getSafeStatusConfig(item.status).text }}
              <span v-if="item.status === 'generating'" class="generating-indicator">
                {{ item.images.length }}/{{ item.batch_size }} 张已生成
              </span>
            </span>
          </div>
            <div class="info-actions">
              <button 
                @click="downloadAllImages(item.images)"
                class="btn btn-primary"
              >
                批量下载
              </button>
              <button 
                @click="deleteHistory(item.id)"
                class="btn btn-danger"
              >
                删除
              </button>
            </div>
          </div>
        </div>
      </div>
    </div>
    
    <!-- 分页 -->
    <div v-if="!isLoading && historyItems.length > 0" class="pagination">
      <button 
        @click="handlePageChange(currentPage - 1)" 
        :disabled="currentPage === 1"
        class="btn btn-secondary"
      >
        上一页
      </button>
      <span class="page-info">
        第 {{ currentPage }} 页 / 共 {{ totalPages }} 页 (总计 {{ totalItems }} 条记录)
      </span>
      <button 
        @click="handlePageChange(currentPage + 1)" 
        :disabled="currentPage === totalPages"
        class="btn btn-secondary"
      >
        下一页
      </button>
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
            :src="currentImage.url" 
            :alt="`Generated image ${currentImageIndex + 1}`"
            class="modal-image"
          >
          <div class="modal-image-info">
            {{ currentImageIndex + 1 }} / {{ modalImages.length }}
          </div>
        </div>
        
        <!-- 图片导航 -->
        <button 
          class="modal-nav-btn modal-nav-right"
          @click="navigateImage(1)"
          :disabled="currentImageIndex === modalImages.length - 1"
        >
          →
        </button>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, computed, onMounted, onUnmounted } from 'vue'
import apiClient from '@/utils/axios'



// 响应式状态
const isLoading = ref(false)
const historyItems = ref<any[]>([])
const searchQuery = ref('')
const currentPage = ref(1)
const itemsPerPage = ref(5)
const totalItems = ref(0) // 总记录数
const totalPages = ref(1) // 总页数
const autoRefreshInterval = ref<number | null>(null) // 自动刷新定时器
const autoRefreshEnabled = ref(true) // 是否启用自动刷新

// 定义状态配置类型
interface StatusConfig {
  text: string;
  color: string;
  icon: string;
}

// 状态样式映射
const statusConfig: Record<string, StatusConfig> = {
  generating: {
    text: '生成中',
    color: '#FF9800',
    icon: '⏳'
  },
  success: {
    text: '成功',
    color: '#4CAF50',
    icon: '✅'
  },
  failed: {
    text: '失败',
    color: '#F44336',
    icon: '❌'
  },
  pending: {
    text: '等待中',
    color: '#9E9E9E',
    icon: '⏱️'
  }
};

// 获取安全的状态配置
const getSafeStatusConfig = (status: string | undefined): StatusConfig => {
  const safeStatus = status || 'pending';
  // 创建默认配置，确保总是返回有效的StatusConfig
  const defaultConfig: StatusConfig = {
    text: '等待中',
    color: '#9E9E9E',
    icon: '⏱️'
  };
  return statusConfig[safeStatus] as StatusConfig || defaultConfig;
}

// 图片模态框相关状态
const isModalOpen = ref(false)
const modalImages = ref<any[]>([])
const currentImageIndex = ref(0)
const currentImage = computed(() => {
  return modalImages.value[currentImageIndex.value]
})

// 格式化日期
const formatDate = (date: string) => {
  return new Date(date).toLocaleString('zh-CN')
}

// 加载历史记录
const loadHistory = async (resetPage = true) => {
  // 只有在重置页面或首次加载时才显示全局加载状态
  if (resetPage) {
    isLoading.value = true
  }
  
  try {
    // 调用API获取历史记录，支持分页
    const response = await apiClient.get('/history', {
      params: {
        page: resetPage ? 1 : currentPage.value,
        page_size: itemsPerPage.value
      }
    })
    
    if (response.data.success) {
      const newHistory = response.data.history
      
      // 更新分页信息
      totalItems.value = response.data.total || 0
      totalPages.value = response.data.total_pages || 1
      
      if (resetPage) {
        // 如果是重置页码，直接替换整个列表
        historyItems.value = newHistory
        currentPage.value = 1
      } else {
        // 如果不是重置页码，只更新状态变化的记录，不刷新整个页面
        // 遍历新获取的历史记录
        newHistory.forEach((newItem: any) => {
          // 查找是否已存在该记录
          const existingIndex = historyItems.value.findIndex(item => item.id === newItem.id)
          
          if (existingIndex !== -1) {
            // 如果记录已存在，只更新状态和图片（如果有变化）
            const existingItem = historyItems.value[existingIndex]
            
            // 只有当状态或图片数量变化时才更新
            if (existingItem.status !== newItem.status || 
                existingItem.images.length !== newItem.images.length) {
              // 直接更新现有对象的属性，避免创建新对象导致的重新渲染
              existingItem.status = newItem.status
              existingItem.images = newItem.images
              existingItem.completed_at = newItem.completed_at
              existingItem.error_message = newItem.error_message
              
              // 触发响应式更新
              historyItems.value.splice(existingIndex, 1, { ...existingItem })
            }
          } else {
            // 如果记录不存在，添加到列表末尾
            historyItems.value.push(newItem)
          }
        })
        
        // 确保列表长度不超过每页大小
        if (historyItems.value.length > itemsPerPage.value) {
          historyItems.value = historyItems.value.slice(-itemsPerPage.value)
        }
      }
    } else {
      throw new Error('获取历史记录失败')
    }
  } catch (error) {
    console.error('加载历史记录失败:', error)
    // 显示错误信息给用户
    alert(`加载历史记录失败: ${error instanceof Error ? error.message : '未知错误'}`)
  } finally {
    // 只有在重置页面或首次加载时才隐藏全局加载状态
    if (resetPage) {
      isLoading.value = false
    }
  }
}

// 刷新历史记录
const refreshHistory = () => {
  // 手动刷新时明确重置页码
  loadHistory(true)
}

// 下载单个图片
const downloadImage = (image: any) => {
  // 创建一个临时链接来下载图片
  const link = document.createElement('a')
  link.href = image.url
  link.download = image.filename
  document.body.appendChild(link)
  link.click()
  document.body.removeChild(link)
}

// 批量下载图片
const downloadAllImages = async (images: any[]) => {
  try {
    // 调用批量下载API
    const response = await apiClient.post('/download-batch', {
      images
    })
    
    if (response.data.success) {
      // 批量下载图片，遍历所有图片并调用下载函数
      response.data.images.forEach((image: any) => {
        downloadImage(image)
      })
    } else {
      throw new Error(response.data.error || '批量下载失败')
    }
  } catch (err) {
    console.error('批量下载失败:', err)
    alert('批量下载失败，请重试')
    
    // 如果API调用失败，回退到直接下载
    images.forEach(image => {
      downloadImage(image)
    })
  }
}

// 打开图片模态框
const openImageModal = (images: any[], index: number) => {
  modalImages.value = images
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
  if (newIndex >= 0 && newIndex < modalImages.value.length) {
    currentImageIndex.value = newIndex
  }
}

// 处理页码变化
const handlePageChange = (newPage: number) => {
  // 更新当前页码
  currentPage.value = newPage
  // 重新加载数据
  loadHistory(false)
}

// 删除历史记录
const deleteHistory = async (id: string) => {
  if (confirm('确定要删除这条历史记录吗？删除后将无法恢复。')) {
    try {
      // 调用API删除历史记录
      const response = await apiClient.delete(`/history/${id}`)
      
      if (response.data.success) {
        // 重新加载当前页数据，确保数据一致性
        loadHistory(false)
        // 显示成功提示
        alert('记录删除成功')
      } else {
        throw new Error(response.data.error || '删除失败')
      }
    } catch (error) {
      console.error('删除历史记录失败:', error)
      // 显示错误提示
      alert(`删除失败: ${error instanceof Error ? error.message : '未知错误'}`)
    }
  }
}

// 过滤历史记录
const filteredHistory = computed(() => {
  let filtered = historyItems.value
  
  if (searchQuery.value) {
    const query = searchQuery.value.toLowerCase()
    filtered = historyItems.value.filter(item => 
      item.id.toLowerCase().includes(query) ||
      item.prompt.toLowerCase().includes(query)
    )
  }
  
  return filtered
})



// 启动自动刷新
const startAutoRefresh = () => {
  if (autoRefreshInterval.value) {
    clearInterval(autoRefreshInterval.value)
  }
  
  // 每3秒自动刷新一次历史记录
  autoRefreshInterval.value = window.setInterval(() => {
    if (autoRefreshEnabled.value) {
      // 查找当前正在生成中的记录
      const generatingRecords = historyItems.value.filter(item => 
        item.status === 'generating' || item.status === 'pending'
      )
      
      // 如果有正在生成中的记录，才执行刷新
      if (generatingRecords.length > 0) {
        // 只更新当前页的历史记录，不重置页码
        loadHistory(false)
      }
    }
  }, 3000)
}

// 停止自动刷新
const stopAutoRefresh = () => {
  if (autoRefreshInterval.value) {
    clearInterval(autoRefreshInterval.value)
    autoRefreshInterval.value = null
  }
}

// 组件挂载时加载历史记录并启动自动刷新
onMounted(() => {
  loadHistory()
  startAutoRefresh()
})

// 组件卸载时清除定时器
onUnmounted(() => {
  stopAutoRefresh()
})
</script>

<style scoped>
.history-container {
  max-width: 100%;
  width: 100%;
  margin: 0 auto;
  background-color: white;
  padding: 30px;
  border-radius: 8px;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  box-sizing: border-box;
}

.title {
  text-align: center;
  color: #333;
  margin-bottom: 20px;
  font-size: 24px;
}

.controls {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 20px;
  gap: 16px;
  flex-wrap: wrap;
}

.filter-section {
  display: flex;
  align-items: center;
  gap: 10px;
  flex: 1;
  min-width: 250px;
}

.form-label {
  font-weight: bold;
  color: #555;
  white-space: nowrap;
}

.form-input {
  padding: 10px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  flex: 1;
  min-width: 200px;
}

.loading-state {
  text-align: center;
  padding: 40px 0;
  color: #666;
}

.loading-spinner {
  width: 40px;
  height: 40px;
  border: 4px solid #f3f3f3;
  border-top: 4px solid #4CAF50;
  border-radius: 50%;
  margin: 0 auto 20px;
  animation: spin 1s linear infinite;
}

@keyframes spin {
  0% { transform: rotate(0deg); }
  100% { transform: rotate(360deg); }
}

.empty-state {
  text-align: center;
  padding: 60px 0;
  color: #999;
}

.empty-icon {
  font-size: 64px;
  margin-bottom: 16px;
  opacity: 0.5;
}

.empty-hint {
  font-size: 14px;
  margin-top: 8px;
  opacity: 0.7;
}

.history-list {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.history-item {
  border: 1px solid #ddd;
  border-radius: 8px;
  padding: 20px;
  background-color: #fafafa;
  transition: all 0.3s ease;
}

.history-item:hover {
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.1);
  transform: translateY(-2px);
  background-color: white;
}

.history-header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 16px;
  flex-wrap: wrap;
  gap: 10px;
}

.history-title {
  font-size: 16px;
  font-weight: bold;
  color: #333;
}

.history-date {
  font-size: 12px;
  color: #999;
  white-space: nowrap;
}

.history-content {
  display: flex;
  flex-direction: column;
  gap: 16px;
}

.history-images {
  display: flex;
  gap: 12px;
  overflow-x: auto;
  padding-bottom: 10px;
  min-height: 120px;
}

.image-preview {
  position: relative;
  width: 100px;
  height: 100px;
  flex-shrink: 0;
  border-radius: 4px;
  overflow: hidden;
  box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
}

.image-preview {
  position: relative;
  width: 150px;
  height: 150px;
  margin-right: 16px;
  margin-bottom: 16px;
  border: 1px solid #ddd;
  border-radius: 8px;
  overflow: hidden;
  cursor: pointer;
  transition: all 0.3s ease;
  background-color: #f5f5f5;
}

.image-preview:hover {
  transform: translateY(-2px);
  box-shadow: 0 4px 12px rgba(0, 0, 0, 0.15);
  border-color: #2196F3;
}

/* 图片操作按钮 */
.image-actions {
  position: absolute;
  top: 8px;
  right: 8px;
  display: flex;
  flex-direction: column;
  gap: 4px;
  opacity: 0;
  transition: opacity 0.3s ease;
}

.image-preview:hover .image-actions {
  opacity: 1;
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
}

.btn-download:hover {
  background-color: #1976D2;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

/* 预览按钮样式 */
.btn-preview {
  background-color: #4CAF50;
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
}

.btn-preview:hover {
  background-color: #45a049;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.preview-image {
  width: 100%;
  height: 100%;
  object-fit: cover;
  transition: transform 0.3s ease;
}

.image-preview:hover .preview-image {
  transform: scale(1.1);
}

.image-index {
  position: absolute;
  bottom: 4px;
  right: 4px;
  background-color: rgba(0, 0, 0, 0.6);
  color: white;
  font-size: 10px;
  padding: 2px 6px;
  border-radius: 10px;
}

.history-info {
  display: flex;
  flex-direction: column;
  gap: 12px;
}

.info-item {
  display: flex;
  gap: 10px;
  align-items: flex-start;
}

.info-label {
  font-weight: bold;
  color: #555;
  white-space: nowrap;
  min-width: 80px;
  font-size: 14px;
}

.info-value {
  flex: 1;
  margin: 0;
  font-size: 14px;
  color: #333;
  word-break: break-word;
  line-height: 1.4;
}

.status-icon {
  margin-right: 4px;
  font-size: 14px;
  vertical-align: middle;
}

.generating-indicator {
  margin-left: 8px;
  font-size: 12px;
  opacity: 0.8;
  vertical-align: middle;
}

.info-value {
  font-weight: bold;
  display: flex;
  align-items: center;
  gap: 4px;
}

.info-actions {
  display: flex;
  gap: 10px;
  margin-top: 8px;
  flex-wrap: wrap;
}

.btn {
  padding: 10px 20px;
  border: none;
  border-radius: 4px;
  cursor: pointer;
  font-size: 14px;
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

.btn-danger {
  background-color: #dc3545;
  color: white;
}

.btn-danger:hover:not(:disabled) {
  background-color: #c82333;
  transform: translateY(-1px);
  box-shadow: 0 2px 5px rgba(0, 0, 0, 0.2);
}

.btn:disabled {
  background-color: #cccccc;
  cursor: not-allowed;
  transform: none;
  box-shadow: none;
}

.pagination {
  display: flex;
  justify-content: center;
  align-items: center;
  gap: 16px;
  margin-top: 24px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
}

.page-info {
  font-size: 14px;
  color: #666;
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
}

.modal-close-btn {
  position: absolute;
  top: -40px;
  right: 0;
  background: none;
  border: none;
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
  transition: background-color 0.3s ease;
}

.modal-close-btn:hover {
  background-color: rgba(255, 255, 255, 0.2);
}

.modal-nav-btn {
  background: none;
  border: none;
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
  background-color: rgba(255, 255, 255, 0.1);
}

.modal-nav-btn:hover:not(:disabled) {
  background-color: rgba(255, 255, 255, 0.3);
  transform: scale(1.1);
}

.modal-nav-btn:disabled {
  opacity: 0.5;
  cursor: not-allowed;
  transform: none;
}

.modal-nav-left {
  margin-right: 20px;
}

.modal-nav-right {
  margin-left: 20px;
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
  box-shadow: 0 0 30px rgba(0, 0, 0, 0.5);
}

.modal-image-info {
  position: absolute;
  bottom: 20px;
  right: 20px;
  background-color: rgba(0, 0, 0, 0.6);
  color: white;
  padding: 8px 16px;
  border-radius: 20px;
  font-size: 14px;
  font-weight: bold;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .history-container {
    padding: 16px;
  }
  
  .controls {
    flex-direction: column;
    align-items: stretch;
  }
  
  .filter-section {
    width: 100%;
  }
  
  .history-header {
    flex-direction: column;
    align-items: stretch;
  }
  
  .history-images {
    gap: 8px;
  }
  
  .image-preview {
    width: 80px;
    height: 80px;
    cursor: pointer;
  }
  
  /* 模态框响应式调整 */
  .image-modal-content {
    width: 95%;
    height: 90%;
  }
  
  .modal-nav-btn {
    font-size: 28px;
    width: 50px;
    height: 50px;
  }
  
  .modal-nav-left {
    margin-right: 10px;
  }
  
  .modal-nav-right {
    margin-left: 10px;
  }
  
  .modal-image-info {
    bottom: 10px;
    right: 10px;
    font-size: 12px;
    padding: 6px 12px;
  }
  
  .modal-close-btn {
    font-size: 28px;
    width: 35px;
    height: 35px;
    top: -35px;
  }
}
</style>
