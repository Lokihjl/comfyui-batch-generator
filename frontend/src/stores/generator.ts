import { defineStore } from 'pinia'
import apiClient from '../utils/axios'

export interface ImageResult {
  filename: string
  path: string
  url: string
}

export const useGeneratorStore = defineStore('generator', {
  state: () => ({
    isGenerating: false,
    results: [] as ImageResult[],
    error: '',
    batchSize: 2,
    progress: 0, // 生成进度，0-100
    currentImage: 0, // 当前正在生成的图片索引
    requestId: '' // 请求ID
  }),
  
  getters: {
    hasResults: (state) => state.results.length > 0,
    isIdle: (state) => !state.isGenerating,
    progressText: (state) => `${state.progress}%`
  },
  
  actions: {
    async generateImages(prompts: Array<{prompt: string, count: number}>, width: number, height: number) {
      this.isGenerating = true
      this.results = []
      this.error = ''
      this.progress = 0 // 初始化进度
      this.currentImage = 0 // 初始化当前图片索引
      this.requestId = '' // 重置请求ID
      
      // 启动模拟进度更新
      const progressInterval = this._startProgressSimulation()
      
      try {
        const response = await apiClient.post('/generate', {
          prompts,
          width,
          height
        })
        
        if (response.data.success) {
          this.requestId = response.data.request_id || '' // 保存请求ID
          
          if (response.data.results && Array.isArray(response.data.results) && response.data.results.length > 0) {
            // 同步返回结果
            this.results = response.data.results
            this.error = ''
          } else {
            // 异步返回，显示提示信息
            this.error = response.data.message || '图片生成任务已提交，请稍后在历史查询中查看结果'
          }
          
          this.progress = 100 // 生成任务已提交，进度设置为100%
        } else {
          // 后端返回错误，检查是否有request_id
          if (response.data.request_id) {
            // 如果有request_id，说明生成已经开始，引导用户去历史查看结果
            this.requestId = response.data.request_id
            this.error = `图片生成任务已提交（ID: ${response.data.request_id}），请稍后在历史查询中查看结果`
            this.progress = 100
          } else {
            // 没有request_id，说明生成没有开始
            this.error = response.data.error || '生成失败，请重试'
            this.progress = 0 // 生成失败，重置进度
          }
        }
      } catch (err) {
        // 网络错误或其他异常
        // 如果进度已经开始（大于0），说明生成已经提交，引导用户去历史查看结果
        if (this.progress > 0) {
          this.error = '图片生成任务已提交，请稍后在历史查询中查看结果'
          this.progress = 100
        } else {
          // 进度为0，说明生成没有开始，显示连接错误
          this.error = this._handleError(err)
          this.progress = 0 // 出错时重置进度
          this.currentImage = 0
        }
      } finally {
        this.isGenerating = false
        // 清除进度更新定时器
        clearInterval(progressInterval)
        // 如果生成完成但进度未达到100%，则设置为100%
        if (!this.isGenerating && this.progress !== 0 && this.progress < 100) {
          this.progress = 100
        }
      }
    },
    
    _startProgressSimulation(): number {
      /** 启动模拟进度更新 */
      let currentProgress = 0
      const interval = setInterval(() => {
        if (this.isGenerating && currentProgress < 90) {
          // 随机增加1-5%的进度，最大到90%
          currentProgress += Math.floor(Math.random() * 5) + 1
          currentProgress = Math.min(currentProgress, 90)
          this.progress = currentProgress
        }
      }, 500) // 每500ms更新一次进度
      
      return interval
    },
    
    clearResults() {
      this.results = []
      this.error = ''
      this.progress = 0
      this.currentImage = 0
      this.requestId = ''
    },
    
    _handleError(err: unknown): string {
      if (err instanceof Error) {
        return err.message
      }
      if (typeof err === 'object' && err !== null && 'message' in err) {
        return String(err.message)
      }
      return '生成失败，请检查网络连接或ComfyUI服务是否正常'
    }
  }
})
