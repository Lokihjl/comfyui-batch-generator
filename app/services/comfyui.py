import requests
import time
import os
import logging
from ..config import Config

logger = logging.getLogger(__name__)

class ComfyUIGenerator:
    """ComfyUI图片生成器"""
    
    def __init__(self, api_url: str, output_dir: str, max_generation_time: int = 60):
        self.api_url = api_url
        self.output_dir = output_dir
        self.max_generation_time = max_generation_time
        # 确保输出目录存在
        os.makedirs(self.output_dir, exist_ok=True)
        # 从配置中获取ComfyUI参数
        self.config = Config()
        
    def check_comfyui_availability(self) -> bool:
        """检查ComfyUI接口是否可用"""
        try:
            # 发送HEAD请求检查ComfyUI是否可用
            response = requests.head(f"{self.api_url}", timeout=5)
            return response.status_code == 200
        except requests.exceptions.RequestException as e:
            logger.error(f"检查ComfyUI可用性失败: {e}")
            return False
    
    def get_available_models(self) -> list:
        """获取ComfyUI可用的模型列表"""
        logger.info("开始获取ComfyUI可用模型列表")
        
        try:
            # 调用ComfyUI API获取可用模型列表
            response = requests.get(f"{self.api_url}/model_list")
            response.raise_for_status()
            
            model_list = response.json()
            logger.debug(f"获取到模型列表: {model_list}")
            
            # 提取模型名称列表
            if isinstance(model_list, dict) and 'models' in model_list:
                return model_list['models']
            elif isinstance(model_list, list):
                return model_list
            else:
                logger.error(f"ComfyUI返回的模型列表格式异常: {model_list}")
                return []
        except requests.exceptions.RequestException as e:
            logger.error(f"获取ComfyUI模型列表失败: {e}")
            return []
        except ValueError as e:
            logger.error(f"解析ComfyUI模型列表失败: {e}")
            return []
    
    def generate_image(self, prompt: str, index: int, request_id: str, width: int = None, height: int = None, image_name: str = '') -> dict:
        """调用ComfyUI API生成单张图片"""
        logger.info(f"请求 {request_id} 开始生成图片 #{index+1}，提示词: {prompt[:50]}...")
        
        # 构建ComfyUI API请求payload
        payload = self._build_payload(prompt, index, width, height)
        
        try:
            # 发送请求到ComfyUI
            logger.debug(f"发送请求到ComfyUI: {self.api_url}/prompt")
            logger.debug(f"请求payload: {payload}")
            
            response = requests.post(f"{self.api_url}/prompt", json=payload)
            response.raise_for_status()
            
            prompt_id = response.json().get('prompt_id')
            if not prompt_id:
                raise ValueError("Failed to get prompt_id from ComfyUI")
            
            logger.info(f"请求 {request_id} 获取到prompt_id: {prompt_id}，等待生成完成...")
            
            # 等待生成完成，传递request_id和image_name
            return self._wait_for_generation(prompt_id, index, request_id, image_name)
        except requests.exceptions.RequestException as e:
            error_msg = f"ComfyUI API调用失败: {e}"
            logger.error(f"请求 {request_id} {error_msg}")
            # 增强错误信息，帮助用户理解问题
            if hasattr(e, 'response') and e.response:
                try:
                    error_details = e.response.json()
                    logger.error(f"请求 {request_id} ComfyUI错误详情: {error_details}")
                    error_msg += f"，详情: {error_details}"
                except ValueError:
                    # 如果响应不是JSON格式，使用文本响应
                    error_text = e.response.text[:200]  # 只显示前200个字符
                    logger.error(f"请求 {request_id} ComfyUI错误响应: {error_text}")
                    error_msg += f"，响应: {error_text}"
            raise Exception(error_msg)
        except Exception as e:
            logger.error(f"请求 {request_id} 生成图片时发生错误: {e}")
            raise
    
    def _build_payload(self, prompt: str, index: int, width: int = None, height: int = None) -> dict:
        """构建ComfyUI API请求payload"""
        # 使用传入的尺寸或默认配置
        use_width = width if width else self.config.WIDTH
        use_height = height if height else self.config.HEIGHT
        
        return {
            "prompt": {
                "3": {
                    "class_type": "KSampler",
                    "inputs": {
                        "cfg": self.config.CFG,
                        "denoise": 1,
                        "latent_image": ["5", 0],
                        "model": ["4", 0],
                        "negative": ["7", 0],
                        "positive": ["6", 0],
                        "sampler_name": self.config.SAMPLER_NAME,
                        "scheduler": self.config.SCHEDULER,
                        "seed": 42 + index,
                        "steps": self.config.SAMPLE_STEPS
                    }
                },
                "4": {
                    "class_type": "CheckpointLoaderSimple",
                    "inputs": {
                        "ckpt_name": self.config.CHECKPOINT_NAME
                    }
                },
                "5": {
                    "class_type": "EmptyLatentImage",
                    "inputs": {
                        "batch_size": 1,
                        "height": use_height,
                        "width": use_width
                    }
                },
                "6": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {
                        "clip": ["4", 1],
                        "text": prompt
                    }
                },
                "7": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {
                        "clip": ["4", 1],
                        "text": "bad hands, bad anatomy, worst quality, low quality, blurry"
                    }
                },
                "8": {
                    "class_type": "VAEDecode",
                    "inputs": {
                        "samples": ["3", 0],
                        "vae": ["4", 2]
                    }
                },
                "9": {
                    "class_type": "SaveImage",
                    "inputs": {
                        "filename_prefix": f"batch_{index}",
                        "images": ["8", 0]
                    }
                }
            },
            "client_id": "comfyui-batch-generator"
        }
    
    def _wait_for_generation(self, prompt_id: str, index: int, request_id: str, image_name: str = '') -> dict:
        """等待图片生成完成"""
        start_time = time.time()
        
        while time.time() - start_time < self.max_generation_time:
            try:
                response = requests.get(f"{self.api_url}/history/{prompt_id}")
                response.raise_for_status()
                history = response.json()
                
                if prompt_id in history:
                    history_entry = history[prompt_id]
                    if 'outputs' in history_entry:
                        outputs = history_entry['outputs']
                        for node_id, node_output in outputs.items():
                            if 'images' in node_output:
                                for image_info in node_output['images']:
                                    return self._save_image(image_info, index, request_id, image_name)
                
                time.sleep(2)  # 每2秒检查一次
            except Exception as e:
                logger.error(f"请求 {request_id} 检查生成状态时出错: {e}")
                time.sleep(2)
        
        raise TimeoutError("Image generation timed out")
    
    def _save_image(self, image_info: dict, index: int, request_id: str, image_name: str = '') -> dict:
        """保存图片到本地，以request_id为目录"""
        # 获取图片数据
        image_data = requests.get(
            f"{self.api_url}/view?filename={image_info['filename']}&subfolder={image_info['subfolder']}&type={image_info['type']}"
        )
        image_data.raise_for_status()
        
        # 创建以request_id命名的目录
        prompt_dir = os.path.join(self.output_dir, request_id)
        os.makedirs(prompt_dir, exist_ok=True)
        
        # 保存图片到本地，使用image_name作为名称前缀
        if image_name:
            output_filename = f"{image_name}_{index}.png"
        else:
            output_filename = f"image_{index}.png"
        
        output_path = os.path.join(prompt_dir, output_filename)
        
        with open(output_path, 'wb') as f:
            f.write(image_data.content)
        
        logger.info(f"图片保存成功: {output_path}")
        
        return {
            'filename': output_filename,
            'path': output_path,
            'url': f"/output/{request_id}/{output_filename}"
        }
