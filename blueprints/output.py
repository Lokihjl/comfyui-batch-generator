from flask import Blueprint, send_from_directory

# 创建蓝图
output_bp = Blueprint('output', __name__, url_prefix='/output')

@output_bp.route('/<path:filename>')
def serve_output(filename):
    """提供生成的图片"""
    from app.config import Config
    config = Config()
    return send_from_directory(config.OUTPUT_DIR, filename)
