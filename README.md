# ComfyUI Batch Generator

一个基于 Flask + Vue 3 的应用程序，用于批量生成图片使用 ComfyUI。

## 功能特性

- 📤 **批量生成图片**：支持输入多个提示词，批量生成多张图片
- 🔄 **同步/异步生成**：根据生成时间自动切换生成模式
- 📊 **生成历史记录**：查看、管理和删除生成记录
- 📁 **图片管理**：自动保存生成的图片，支持批量下载
- ⚙️ **灵活配置**：支持自定义图片尺寸、生成参数等
- 🎨 **自定义图片名称**：支持为生成的图片指定名称前缀
- 🔍 **模型管理**：从ComfyUI获取可用模型列表，支持下拉选择
- 📱 **响应式设计**：适配不同屏幕尺寸
- 💾 **本地配置存储**：配置保存在浏览器本地存储中，持久化保存

## 技术栈

### 后端
- **Python 3.12**：主要开发语言
- **Flask**：Web 框架
- **SQLAlchemy**：ORM 框架，用于数据库操作
- **SQLite**：轻量级数据库，用于存储生成记录

### 前端
- **Vue 3**：前端框架
- **TypeScript**：类型安全的 JavaScript 超集
- **Pinia**：状态管理库
- **Vue Router**：路由管理
- **Axios**：HTTP 客户端，用于与后端 API 交互
- **Vite**：构建工具

### 其他
- **ComfyUI API**：用于实际生成图片

## 项目结构

```
comfyui-batch-generator/
├── app/                 # 后端应用代码
│   ├── config.py        # 应用配置
│   ├── models/          # 数据库模型和配置
│   │   ├── __init__.py  # 数据库模型定义
│   │   └── database.py  # 数据库连接配置
│   └── services/        # 业务逻辑服务
│       └── comfyui.py   # ComfyUI API 交互服务
├── blueprints/          # Flask 蓝图
│   ├── api.py           # API 路由定义
│   ├── output.py        # 输出文件服务
│   └── static.py        # 静态文件服务
├── frontend/            # 前端应用代码
│   ├── src/             # 前端源代码
│   ├── dist/            # 前端构建产物
│   └── package.json     # 前端依赖配置
├── output/              # 生成图片的输出目录
├── run.py               # 应用入口文件
├── generate_fake_data.py # 测试数据生成脚本
├── comfyui_batch.db     # SQLite 数据库文件
├── package.json         # 项目脚本配置
└── pyproject.toml       # Python 项目配置
```

## 安装和配置

### 1. 克隆项目

```bash
git clone <repository-url>
cd comfyui-batch-generator
```

### 2. 安装依赖

#### 后端依赖

```bash
pip install -r requirements.txt
```

#### 前端依赖

```bash
cd frontend
npm install
```

### 3. 配置

#### ComfyUI 配置

确保你已经安装并运行了 ComfyUI。在 `app/config.py` 文件中，你可以配置 ComfyUI API 的相关参数：

```python
class Config:
    COMFYUI_API_URL = "http://localhost:8188"  # ComfyUI API 地址
    CHECKPOINT_NAME = "NetaYumev35_pretrained_all_in_one.safetensors"  # 模型名称
    WIDTH = 512  # 默认图片宽度
    HEIGHT = 512  # 默认图片高度
    SAMPLE_STEPS = 20  # 采样步数
    CFG = 8  # CFG 缩放值
    SAMPLER_NAME = "euler"  # 采样器名称
    SCHEDULER = "normal"  # 调度器名称
```

#### 应用配置

你还可以调整其他配置参数：

```python
MAX_GENERATION_TIME = 120  # 最大生成时间（秒）
DEFAULT_BATCH_SIZE = 1  # 默认批量生成数量
MIN_BATCH_SIZE = 1  # 最小批量生成数量
MAX_BATCH_SIZE = 10  # 最大批量生成数量
# 图片尺寸配置
DEFAULT_WIDTH = 1024
DEFAULT_HEIGHT = 1024
MIN_WIDTH = 512
MAX_WIDTH = 2048
MIN_HEIGHT = 512
MAX_HEIGHT = 2048
```

## 运行项目

### 1. 开发模式

你可以使用以下命令同时启动前端和后端开发服务器：

```bash
npm run dev
```

这将：
- 在 http://localhost:5000 启动后端 Flask 服务器
- 在 http://localhost:5173 启动前端 Vite 开发服务器

### 2. 单独运行

#### 只运行后端

```bash
python run.py
```

或使用 npm 脚本：

```bash
npm run dev:backend
```

#### 只运行前端

```bash
npm run dev:frontend
```

### 3. 生产模式

首先构建前端：

```bash
npm run build
```

然后启动后端服务器：

```bash
python run.py
```

应用将在 http://localhost:5000 运行。

## API 文档

### 1. 批量生成图片

**POST** `/api/generate`

**请求体**：
```json
{
  "prompts": [
    {
      "prompt": "a beautiful landscape",
      "count": 2,
      "name": "landscape"
    },
    {
      "prompt": "a cute cat",
      "count": 1,
      "name": "cat"
    }
  ],
  "width": 1024,
  "height": 1024
}
```

**响应**：
```json
{
  "success": true,
  "results": [
    {
      "filename": "image_0.png",
      "path": "output/xxx/image_0.png",
      "url": "/output/xxx/image_0.png"
    },
    // 更多图片...
  ],
  "batch_size": 3,
  "request_id": "xxx"
}
```

### 2. 获取生成历史

**GET** `/api/history`

**查询参数**：
- `page`: 页码，默认为 1
- `page_size`: 每页数量，默认为 5

**响应**：
```json
{
  "success": true,
  "history": [
    {
      "id": "xxx",
      "created_at": "2025-12-18 06:40:13",
      "prompt": "a beautiful landscape",
      "batch_size": 2,
      "status": "success",
      "images": [
        {
          "filename": "image_0.png",
          "path": "output/xxx/image_0.png",
          "url": "/output/xxx/image_0.png"
        },
        // 更多图片...
      ]
    },
    // 更多记录...
  ],
  "total": 10,
  "page": 1,
  "page_size": 5,
  "total_pages": 2
}
```

### 3. 删除生成记录

**DELETE** `/api/history/<record_id>`

**响应**：
```json
{
  "success": true,
  "message": "记录删除成功"
}
```

### 4. 批量下载图片

**POST** `/api/download-batch`

**请求体**：
```json
{
  "images": [
    {
      "filename": "image_0.png",
      "url": "/output/xxx/image_0.png"
    },
    // 更多图片...
  ]
}
```

**响应**：
```json
{
  "success": true,
  "message": "批量下载请求已处理，前端将开始下载图片",
  "images": [/* 图片列表 */]
}
```

## 使用说明

### 1. 配置ComfyUI

1. 点击导航栏中的"配置"
2. 输入ComfyUI API地址（例如：`http://localhost:8188`）
3. 点击"获取模型列表"按钮，从ComfyUI获取可用模型
4. 在下拉菜单中选择要使用的模型，或手动输入模型名称
5. 调整其他参数（图片尺寸、采样步数等）
6. 配置会自动保存到浏览器本地存储

### 2. 生成图片

1. 在首页输入一个或多个提示词
2. 为每个提示词设置生成数量
3. （可选）为每个提示词指定自定义名称，生成的图片将使用此名称作为前缀
4. 调整图片尺寸（可选）
5. 点击"生成"按钮开始生成
6. 生成过程中会显示进度
7. 生成完成后，结果会自动保存到历史记录中
8. 如果生成时间较长，会自动切换为异步模式，完成后可在历史记录中查看结果

### 3. 查看历史记录

1. 点击导航栏中的"历史记录"
2. 浏览生成的记录
3. 点击记录查看详细信息和生成的图片
4. 可以删除不需要的记录（会同时删除关联的图片文件）
5. 支持批量下载生成的图片

## 开发说明

### 代码结构

#### 后端

- **app/config.py**: 应用配置类，包含所有可配置参数
- **app/models/**: 数据库模型定义和数据库连接配置
- **app/services/comfyui.py**: ComfyUI API 交互服务，负责调用 ComfyUI 生成图片
- **blueprints/api.py**: API 路由定义，处理前端请求
- **blueprints/output.py**: 输出文件服务，提供生成图片的访问
- **blueprints/static.py**: 静态文件服务，提供前端构建产物的访问
- **run.py**: 应用入口文件，初始化 Flask 应用

#### 前端

- **frontend/src/**: 前端源代码
- **frontend/src/components/**: Vue 组件
- **frontend/src/views/**: 页面组件
- **frontend/src/stores/**: Pinia 状态管理
- **frontend/src/router/**: Vue Router 路由配置
- **frontend/src/utils/**: 工具函数

### 添加新功能

1. **后端**：
   - 在 `app/services/` 目录下添加新的服务类
   - 在 `blueprints/api.py` 中添加新的 API 路由
   - 在 `app/models/` 中添加新的数据库模型（如果需要）

2. **前端**：
   - 在 `frontend/src/views/` 中添加新的页面组件
   - 在 `frontend/src/stores/` 中添加新的状态管理
   - 在 `frontend/src/router/index.ts` 中添加新的路由
   - 在 `frontend/src/components/` 中添加新的组件

## 部署说明

### 生产环境部署

1. 构建前端：
   ```bash
   npm run build
   ```

2. 使用 WSGI 服务器部署后端，例如 Gunicorn：
   ```bash
   gunicorn run:app
   ```

3. 配置反向代理（例如 Nginx）：
   ```nginx
   server {
       listen 80;
       server_name your-domain.com;

       location / {
           proxy_pass http://127.0.0.1:8000;
           proxy_set_header Host $host;
           proxy_set_header X-Real-IP $remote_addr;
           proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
           proxy_set_header X-Forwarded-Proto $scheme;
       }

       location /output {
           alias /path/to/comfyui-batch-generator/output;
       }
   }
   ```

### Docker 部署

可以创建一个 Dockerfile 来构建 Docker 镜像，例如：

```dockerfile
FROM python:3.12

WORKDIR /app

# 安装 Python 依赖
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# 安装 Node.js 和 npm
RUN apt-get update && apt-get install -y nodejs npm

# 构建前端
COPY frontend/ frontend/
RUN cd frontend && npm install && npm run build

# 复制后端代码
COPY . .

# 运行应用
CMD ["gunicorn", "run:app"]
```

## 许可证

MIT License

## 贡献

欢迎提交 Issue 和 Pull Request！

## 联系方式

如有问题或建议，欢迎通过以下方式联系：

- GitHub Issues: [项目地址](https://github.com/Lokihjl/comfyui-batch-generator/issues)
- 邮箱: loki_hjl@163.com
