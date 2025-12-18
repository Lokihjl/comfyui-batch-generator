from flask import Blueprint, send_from_directory

# 创建蓝图
static_bp = Blueprint('static', __name__)

# 配置实例，通过Flask应用的配置获取

@static_bp.route('/<path:filename>')
def static_files(filename):
    """提供前端静态文件"""
    from app.config import Config
    config = Config()
    return send_from_directory(config.STATIC_DIR, filename)
