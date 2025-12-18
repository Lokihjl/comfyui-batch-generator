import os

class Config:
    """应用配置类"""
    COMFYUI_API_URL = "http://localhost:8188"
    OUTPUT_DIR = os.path.join(os.getcwd(), "output")  # 使用绝对路径
    STATIC_DIR = os.path.join(os.getcwd(), "frontend", "dist")
    MAX_GENERATION_TIME = 120  # 最大生成时间（秒），增加到120秒以适应复杂生成任务
    DEFAULT_BATCH_SIZE = 1
    MIN_BATCH_SIZE = 1
    MAX_BATCH_SIZE = 10
    # 图片尺寸配置
    DEFAULT_WIDTH = 1024
    DEFAULT_HEIGHT = 1024
    MIN_WIDTH = 512
    MAX_WIDTH = 2048
    MIN_HEIGHT = 512
    MAX_HEIGHT = 2048
    # ComfyUI配置
    CHECKPOINT_NAME = "NetaYumev35_pretrained_all_in_one.safetensors"  # 可以根据实际情况修改
    WIDTH = 512
    HEIGHT = 512
    SAMPLE_STEPS = 20
    CFG = 8
    SAMPLER_NAME = "euler"
    SCHEDULER = "normal"
