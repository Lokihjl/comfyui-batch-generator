import axios, { AxiosError } from 'axios'

const apiClient = axios.create({
  baseURL: '/api',
  timeout: 60000,
  headers: {
    'Content-Type': 'application/json'
  }
})

// 添加请求拦截器
apiClient.interceptors.request.use(
  config => {
    return config
  },
  error => {
    return Promise.reject(error)
  }
)

// 添加响应拦截器
apiClient.interceptors.response.use(
  response => {
    return response
  },
  (error: AxiosError) => {
    let errorMessage = '请求失败，请稍后重试'
    
    if (error.response) {
      // 服务器返回了错误状态码
      const status = error.response.status
      
      // 优先使用服务器返回的错误信息
      if (error.response.data && typeof error.response.data === 'object' && 'error' in error.response.data) {
        errorMessage = String(error.response.data.error)
      } else {
        // 如果服务器没有返回明确的错误信息，使用默认的错误信息
        switch (status) {
          case 400:
            errorMessage = '请求参数错误，请检查输入'
            break
          case 401:
            errorMessage = '未授权，请重新登录'
            break
          case 403:
            errorMessage = '禁止访问'
            break
          case 404:
            errorMessage = '请求的资源不存在'
            break
          case 500:
            errorMessage = '服务器内部错误，请稍后重试'
            break
          case 502:
            errorMessage = '网关错误，请检查ComfyUI服务是否正常运行'
            break
          case 503:
            errorMessage = '服务不可用，请稍后重试'
            break
          case 504:
            errorMessage = '请求超时，请检查ComfyUI服务是否正常运行'
            break
          default:
            errorMessage = `服务器错误 (${status})`
        }
      }
    } else if (error.request) {
      // 请求已发出，但没有收到响应
      errorMessage = '无法连接到服务器，请检查网络连接或ComfyUI服务是否正常运行'
    }
    
    // 创建一个新的Error对象，包含自定义的错误信息
    const customError = new Error(errorMessage)
    return Promise.reject(customError)
  }
)

export default apiClient
