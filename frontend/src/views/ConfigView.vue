<template>
  <div class="config-container">
    <h1 class="title">配置管理</h1>
    
    <div class="config-section">
      <h2 class="section-title">ComfyUI 配置</h2>
      <form class="config-form" @submit.prevent="saveConfig">
        <!-- ComfyUI API地址 -->
        <div class="form-group">
          <label for="comfyuiUrl" class="form-label">ComfyUI API 地址</label>
          <div class="input-with-button">
            <input 
              type="url" 
              id="comfyuiUrl" 
              v-model="config.comfyuiUrl"
              placeholder="http://localhost:8188"
              class="form-input"
              required
            >
            <button 
              type="button" 
              @click="fetchModels" 
              :disabled="isFetchingModels"
              class="btn btn-secondary btn-small"
              title="刷新模型列表"
            >
              <span v-if="isFetchingModels">⏳</span>
              {{ isFetchingModels ? '刷新中...' : '刷新模型' }}
            </button>
          </div>
          <div class="form-hint">ComfyUI服务的API地址，默认是http://localhost:8188</div>
        </div>
        
        <!-- 模型名称 -->
        <div class="form-group">
          <label for="checkpointName" class="form-label">模型名称</label>
          <div class="input-with-button">
            <input 
              type="text" 
              id="checkpointName" 
              v-model="config.checkpointName"
              placeholder="选择或输入模型名称"
              class="form-input"
              list="modelOptions"
              required
            >
            <datalist id="modelOptions">
              <option 
                v-for="model in availableModels" 
                :key="model"
                :value="model"
              >{{ model }}</option>
            </datalist>
          </div>
          <div class="form-hint">从下拉列表中选择模型，或直接输入模型名称</div>
          <div v-if="availableModels.length === 0" class="no-models-hint">
            <span class="hint-icon">⚠️</span>
            未获取到模型列表，您可以直接输入模型名称
          </div>
        </div>
        
        <div class="form-row">
          <!-- 默认宽度 -->
          <div class="form-group">
            <label for="defaultWidth" class="form-label">默认宽度</label>
            <input 
              type="number" 
              id="defaultWidth" 
              v-model.number="config.defaultWidth"
              min="512"
              max="2048"
              step="64"
              class="form-input"
              required
            >
            <div class="form-hint">生成图片的默认宽度</div>
          </div>
          
          <!-- 默认高度 -->
          <div class="form-group">
            <label for="defaultHeight" class="form-label">默认高度</label>
            <input 
              type="number" 
              id="defaultHeight" 
              v-model.number="config.defaultHeight"
              min="512"
              max="2048"
              step="64"
              class="form-input"
              required
            >
            <div class="form-hint">生成图片的默认高度</div>
          </div>
        </div>
        
        <div class="form-row">
          <!-- 采样步数 -->
          <div class="form-group">
            <label for="sampleSteps" class="form-label">采样步数</label>
            <input 
              type="number" 
              id="sampleSteps" 
              v-model.number="config.sampleSteps"
              min="1"
              max="100"
              step="1"
              class="form-input"
              required
            >
            <div class="form-hint">生成图片的采样步数，步数越多效果越好但速度越慢</div>
          </div>
          
          <!-- CFG 缩放值 -->
          <div class="form-group">
            <label for="cfg" class="form-label">CFG 缩放值</label>
            <input 
              type="number" 
              id="cfg" 
              v-model.number="config.cfg"
              min="1"
              max="20"
              step="0.5"
              class="form-input"
              required
            >
            <div class="form-hint">CFG缩放值，控制生成内容与提示词的匹配程度</div>
          </div>
        </div>
        
        <div class="form-row">
          <!-- 采样器名称 -->
          <div class="form-group">
            <label for="samplerName" class="form-label">采样器</label>
            <select 
              id="samplerName" 
              v-model="config.samplerName"
              class="form-select"
              required
            >
              <option value="euler">Euler</option>
              <option value="euler_ancestral">Euler Ancestral</option>
              <option value="heun">Heun</option>
              <option value="dpm_2">DPM 2</option>
              <option value="dpm_2_ancestral">DPM 2 Ancestral</option>
              <option value="lms">LMS</option>
              <option value="lms_ancestral">LMS Ancestral</option>
              <option value="dpm_fast">DPM Fast</option>
              <option value="dpm_adaptive">DPM Adaptive</option>
              <option value="dpmpp_2m">DPM++ 2M</option>
              <option value="dpmpp_2s_ancestral">DPM++ 2S Ancestral</option>
              <option value="dpmpp_sde">DPM++ SDE</option>
              <option value="dpmpp_sde_ancestral">DPM++ SDE Ancestral</option>
              <option value="dpmpp_2m_sde">DPM++ 2M SDE</option>
              <option value="dpmpp_2m_sde_ancestral">DPM++ 2M SDE Ancestral</option>
              <option value="ddim">DDIM</option>
              <option value="uni_pc">Uni PC</option>
            </select>
            <div class="form-hint">选择生成图片的采样器算法</div>
          </div>
          
          <!-- 调度器 -->
          <div class="form-group">
            <label for="scheduler" class="form-label">调度器</label>
            <select 
              id="scheduler" 
              v-model="config.scheduler"
              class="form-select"
              required
            >
              <option value="normal">Normal</option>
              <option value="karras">Karras</option>
              <option value="exponential">Exponential</option>
              <option value="polyexponential">Polyexponential</option>
              <option value="simple">Simple</option>
            </select>
            <div class="form-hint">选择生成图片的调度器</div>
          </div>
        </div>
        
        <!-- 保存按钮 -->
        <div class="form-actions">
          <button type="button" @click="resetConfig" class="btn btn-secondary">
            重置
          </button>
          <button type="submit" :disabled="isSaving" class="btn btn-primary">
            <span v-if="isSaving">⏳</span>
            {{ isSaving ? '保存中...' : '保存配置' }}
          </button>
        </div>
      </form>
    </div>
    
    <!-- 测试连接部分 -->
    <div class="config-section">
      <h2 class="section-title">连接测试</h2>
      <div class="test-section">
        <button 
          @click="testConnection" 
          :disabled="isTesting" 
          class="btn btn-secondary"
        >
          <span v-if="isTesting">⏳</span>
          {{ isTesting ? '测试中...' : '测试连接' }}
        </button>
        <div v-if="testResult" class="test-result" :class="testResult.success ? 'success' : 'error'">
          <span class="result-icon">{{ testResult.success ? '✅' : '❌' }}</span>
          <span class="result-message">{{ testResult.message }}</span>
        </div>
      </div>
    </div>
    
    <!-- 配置说明 -->
    <div class="config-section info-section">
      <h2 class="section-title">配置说明</h2>
      <div class="info-content">
        <p>• 所有配置将保存在浏览器本地存储中</p>
        <p>• 配置更改后，新的生成任务将使用新配置</p>
        <p>• 建议先测试连接，确保配置正确</p>
        <p>• 采样器和调度器需要与ComfyUI中可用的选项一致</p>
      </div>
    </div>
  </div>
</template>

<script setup lang="ts">
import { ref, reactive, onMounted, watch } from 'vue'
import apiClient from '@/utils/axios'

// 配置默认值
const defaultConfig = {
  comfyuiUrl: 'http://localhost:8188',
  checkpointName: '',
  defaultWidth: 1024,
  defaultHeight: 1024,
  sampleSteps: 20,
  cfg: 8,
  samplerName: 'euler',
  scheduler: 'normal'
}

// 响应式状态
const config = reactive({ ...defaultConfig })
const isSaving = ref(false)
const isTesting = ref(false)
const isFetchingModels = ref(false)
const testResult = ref<{ success: boolean; message: string } | null>(null)
const availableModels = ref<string[]>([])
const modelFetchError = ref('')

// 从本地存储加载配置
const loadConfig = () => {
  try {
    const savedConfig = localStorage.getItem('comfyui-config')
    if (savedConfig) {
      const parsedConfig = JSON.parse(savedConfig)
      Object.assign(config, parsedConfig)
    }
  } catch (error) {
    console.error('加载配置失败:', error)
  }
}

// 保存配置到本地存储
const saveConfig = async () => {
  isSaving.value = true
  try {
    localStorage.setItem('comfyui-config', JSON.stringify(config))
    // 这里可以添加保存成功的提示
    alert('配置保存成功！')
  } catch (error) {
    console.error('保存配置失败:', error)
    alert('保存配置失败，请重试')
  } finally {
    isSaving.value = false
  }
}

// 重置配置为默认值
const resetConfig = () => {
  Object.assign(config, defaultConfig)
}

// 测试ComfyUI连接
const testConnection = async () => {
  isTesting.value = true
  testResult.value = null
  
  try {
    // 这里需要实现连接测试逻辑
    // 暂时使用简单的GET请求到ComfyUI API
    const response = await fetch(`${config.comfyuiUrl}/system_stats`)
    
    if (response.ok) {
      testResult.value = {
        success: true,
        message: '连接成功！ComfyUI服务可用'
      }
      // 连接成功后自动获取模型列表
      await fetchModels()
    } else {
      testResult.value = {
        success: false,
        message: `连接失败: ${response.status} ${response.statusText}`
      }
    }
  } catch (error) {
    testResult.value = {
      success: false,
      message: `连接失败: ${error instanceof Error ? error.message : '未知错误'}`
    }
  } finally {
    isTesting.value = false
  }
}

// 获取可用模型列表
const fetchModels = async () => {
  isFetchingModels.value = true
  modelFetchError.value = ''
  
  try {
    // 调用后端API获取模型列表
    const response = await apiClient.get('/models')
    
    if (response.data.success) {
      availableModels.value = response.data.models
      // 如果当前配置的模型不在列表中，清空选择
      if (config.checkpointName && !availableModels.value.includes(config.checkpointName)) {
        config.checkpointName = ''
      }
    } else {
      modelFetchError.value = response.data.error || '获取模型列表失败'
      availableModels.value = []
    }
  } catch (error) {
    modelFetchError.value = `获取模型列表失败: ${error instanceof Error ? error.message : '未知错误'}`
    availableModels.value = []
  } finally {
    isFetchingModels.value = false
  }
}

// 监听API地址变化，自动更新模型列表
watch(() => config.comfyuiUrl, () => {
  // 延迟2秒获取模型列表，避免频繁请求
  const timer = setTimeout(() => {
    fetchModels()
  }, 2000)
  
  return () => clearTimeout(timer)
})

// 组件挂载时加载配置和模型列表
onMounted(() => {
  loadConfig()
  // 如果配置中有API地址，尝试获取模型列表
  if (config.comfyuiUrl) {
    fetchModels()
  }
})
</script>

<style scoped>
.config-container {
  max-width: 100%;
  margin: 0 auto;
  background-color: white;
  padding: 30px 20px;
  border-radius: 0;
  box-shadow: 0 2px 10px rgba(0, 0, 0, 0.1);
  width: 100%;
  box-sizing: border-box;
}

/* 响应式调整，在大屏幕上增加左右内边距 */
@media (min-width: 1200px) {
  .config-container {
    padding: 30px 50px;
  }
}

/* 在超大屏幕上限制最大宽度，避免内容过宽影响阅读 */
@media (min-width: 1600px) {
  .config-container {
    max-width: 1500px;
  }
}

.title {
  text-align: center;
  color: #333;
  margin-bottom: 30px;
  font-size: 24px;
}

.config-section {
  margin-bottom: 30px;
  padding: 20px;
  background-color: #f8f9fa;
  border-radius: 8px;
  border: 1px solid #e9ecef;
}

.section-title {
  color: #495057;
  margin-bottom: 20px;
  font-size: 18px;
  border-bottom: 1px solid #e9ecef;
  padding-bottom: 10px;
}

.config-form {
  display: flex;
  flex-direction: column;
  gap: 20px;
}

.form-row {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 20px;
}

.form-group {
  display: flex;
  flex-direction: column;
  gap: 8px;
}

.form-label {
  font-weight: bold;
  color: #555;
  font-size: 14px;
}

.form-input,
.form-select {
  padding: 10px 12px;
  border: 1px solid #ddd;
  border-radius: 4px;
  font-size: 14px;
  transition: border-color 0.3s ease;
}

.form-input:focus,
.form-select:focus {
  outline: none;
  border-color: #2196F3;
  box-shadow: 0 0 0 2px rgba(33, 150, 243, 0.2);
}

.form-hint {
  font-size: 12px;
  color: #6c757d;
  line-height: 1.4;
}

/* 输入框和按钮组合样式 */
.input-with-button {
  display: flex;
  gap: 8px;
}

.input-with-button .form-input {
  flex: 1;
}

/* 小型按钮样式 */
.btn-small {
  padding: 8px 12px;
  font-size: 12px;
  height: 40px;
  align-self: flex-start;
}

.form-actions {
  display: flex;
  gap: 10px;
  justify-content: flex-end;
  margin-top: 10px;
}

/* 模型列表错误提示 */
.no-models-hint {
  font-size: 12px;
  color: #dc3545;
  display: flex;
  align-items: center;
  gap: 4px;
  margin-top: 4px;
}

.hint-icon {
  font-size: 14px;
  vertical-align: middle;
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
  display: inline-flex;
  align-items: center;
  gap: 8px;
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

.test-section {
  display: flex;
  flex-direction: column;
  gap: 15px;
  align-items: flex-start;
}

.test-result {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 15px;
  border-radius: 4px;
  font-size: 14px;
  font-weight: bold;
}

.test-result.success {
  background-color: #d4edda;
  color: #155724;
  border: 1px solid #c3e6cb;
}

.test-result.error {
  background-color: #f8d7da;
  color: #721c24;
  border: 1px solid #f5c6cb;
}

.result-icon {
  font-size: 16px;
}

.result-message {
  flex: 1;
}

.info-section {
  background-color: #e7f3ff;
  border-color: #b3d7ff;
}

.info-content {
  color: #004085;
  line-height: 1.6;
  font-size: 14px;
}

.info-content p {
  margin: 8px 0;
}

/* 响应式设计 */
@media (max-width: 768px) {
  .config-container {
    padding: 16px;
  }
  
  .form-row {
    grid-template-columns: 1fr;
  }
  
  .form-actions {
    flex-direction: column;
  }
  
  .btn {
    width: 100%;
    justify-content: center;
  }
}
</style>