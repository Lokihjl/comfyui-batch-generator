from flask import Flask, send_from_directory
import logging
import os

# 配置日志
logging.basicConfig(
    level=logging.INFO, 
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    encoding='utf-8'  # 确保中文正常显示
)
logger = logging.getLogger(__name__)

# 导入新目录结构中的模块
from app.config import Config
from app.services.comfyui import ComfyUIGenerator
from app.models import Base
from app.models.database import engine

# 确保数据库表已创建
Base.metadata.create_all(bind=engine)

# 创建Flask应用
app = Flask(__name__)
config = Config()  # 实例化Config类
generator = ComfyUIGenerator(config.COMFYUI_API_URL, config.OUTPUT_DIR, config.MAX_GENERATION_TIME)

# 导入蓝图模块
from blueprints import api, static, output

# 初始化API蓝图的生成器和配置实例
api.init_generator(generator, config)

# 注册蓝图
app.register_blueprint(api.api_bp)
app.register_blueprint(static.static_bp)
app.register_blueprint(output.output_bp)

# 主应用路由
@app.route('/')
def index():
    """首页"""
    return send_from_directory(config.STATIC_DIR, 'index.html')

if __name__ == '__main__':
    app.run(debug=True, port=5000)