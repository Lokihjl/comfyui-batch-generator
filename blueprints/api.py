from flask import Blueprint, request, jsonify
import uuid
import logging
from datetime import datetime
from app.models import GenerationRecord, GeneratedImage
from app.models.database import get_db
import threading

# 创建蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 配置日志
logger = logging.getLogger(__name__)

# 配置和生成器实例，通过函数初始化
generator = None
config = None

def init_generator(gen_instance, cfg_instance):
    """初始化生成器和配置实例"""
    global generator, config
    generator = gen_instance
    config = cfg_instance

def _async_generate_images(prompts, width, height, request_id):
    """异步生成图片的内部函数"""
    db = next(get_db())
    try:
        # 计算总批量数量
        total_batch_size = sum(p['count'] for p in prompts)
        
        # 查找生成记录
        generation_record = db.query(GenerationRecord).filter_by(id=request_id).first()
        if not generation_record:
            logger.error(f"找不到生成记录: {request_id}")
            return
        
        # 更新记录状态为生成中
        generation_record.status = 'generating'
        db.commit()
        
        # 调用ComfyUI API生成图片
        results = []
        generated_images = []
        image_index = 0
        
        for prompt_item in prompts:
            prompt = prompt_item['prompt'].strip()
            count = prompt_item['count']
            # 获取图片名称，默认为空
            image_name = prompt_item.get('name', '')
            
            for i in range(count):
                try:
                    # 生成图片，传递图片名称
                    result = generator.generate_image(prompt, image_index, request_id, width, height, image_name)
                    logger.info(f"生成图片结果: {result}")
                    results.append(result)
                    
                    # 创建图片记录
                    image_record = GeneratedImage(
                        filename=result['filename'],
                        path=result['path'],
                        url=result['url'],
                        index=image_index,
                        record_id=request_id
                    )
                    logger.info(f"创建图片记录: {image_record}")
                    generated_images.append(image_record)
                    image_index += 1
                    
                    # 每生成一张图片就更新一次数据库记录，实时反映进度
                    logger.info(f"更新生成进度: {len(generated_images)}/{total_batch_size} 张图片")
                    generation_record.images.append(image_record)
                    db.add(image_record)
                    db.commit()
                except Exception as e:
                    logger.error(f"生成图片失败 (索引 {image_index}): {e}")
                    # 继续生成其他图片，不要因为一张失败而中断全部
                    continue
        
        # 记录生成的图片数量
        logger.info(f"生成完成，共生成 {len(generated_images)} 张图片")
        
        # 更新生成记录状态
        generation_record.status = 'success' if generated_images else 'failed'
        generation_record.completed_at = datetime.utcnow()
        
        if not generated_images:
            generation_record.error_message = "所有图片生成失败"
        
        logger.info(f"保存生成记录到数据库")
        db.commit()
        logger.info(f"异步生成完成 {request_id}，共生成 {len(results)} 张图片")
        
    except Exception as e:
        logger.error(f"异步生成过程中出错: {e}", exc_info=True)
        # 更新记录状态为失败
        try:
            if 'generation_record' in locals():
                generation_record.status = 'failed'
                generation_record.completed_at = datetime.utcnow()
                generation_record.error_message = str(e)
                db.commit()
        except Exception as commit_error:
            logger.error(f"更新生成记录状态失败: {commit_error}")
    finally:
        db.close()

def _sync_generate_images(prompts, width, height, request_id, timeout=60):
    """同步生成图片的内部函数，超过timeout秒则切换到异步生成"""
    import time
    start_time = time.time()
    
    db = next(get_db())
    try:
        # 计算总批量数量
        total_batch_size = sum(p['count'] for p in prompts)
        
        # 查找生成记录
        generation_record = db.query(GenerationRecord).filter_by(id=request_id).first()
        if not generation_record:
            logger.error(f"找不到生成记录: {request_id}")
            return None
        
        # 更新记录状态为生成中
        generation_record.status = 'generating'
        db.commit()
        
        # 调用ComfyUI API生成图片
        results = []
        generated_images = []
        image_index = 0
        
        for prompt_item in prompts:
            prompt = prompt_item['prompt'].strip()
            count = prompt_item['count']
            # 获取图片名称，默认为空
            image_name = prompt_item.get('name', '')
            
            for i in range(count):
                # 检查是否超时
                if time.time() - start_time > timeout:
                    logger.info(f"同步生成超时，切换到异步生成")
                    return None
                
                try:
                    # 生成图片，传递图片名称
                    result = generator.generate_image(prompt, image_index, request_id, width, height, image_name)
                    results.append(result)
                    
                    # 创建图片记录
                    image_record = GeneratedImage(
                        filename=result['filename'],
                        path=result['path'],
                        url=result['url'],
                        index=image_index,
                        record_id=request_id
                    )
                    generated_images.append(image_record)
                    image_index += 1
                    
                    # 每生成一张图片就更新一次数据库记录，实时反映进度
                    logger.info(f"更新生成进度: {len(generated_images)}/{total_batch_size} 张图片")
                    generation_record.images.append(image_record)
                    db.add(image_record)
                    db.commit()
                except Exception as e:
                    logger.error(f"生成图片失败 (索引 {image_index}): {e}")
                    # 继续生成其他图片，不要因为一张失败而中断全部
                    continue
        
        # 更新生成记录状态
        generation_record.status = 'success' if generated_images else 'failed'
        generation_record.completed_at = datetime.utcnow()
        
        if not generated_images:
            generation_record.error_message = "所有图片生成失败"
        
        db.commit()
        logger.info(f"同步生成完成 {request_id}，共生成 {len(results)} 张图片")
        
        return {
            'results': results,
            'batch_size': len(results),
            'request_id': request_id
        }
    except Exception as e:
        logger.error(f"同步生成过程中出错: {e}", exc_info=True)
        # 更新记录状态为失败
        try:
            if 'generation_record' in locals():
                generation_record.status = 'failed'
                generation_record.completed_at = datetime.utcnow()
                generation_record.error_message = str(e)
                db.commit()
        except Exception as commit_error:
            logger.error(f"更新生成记录状态失败: {commit_error}")
        return None
    finally:
        db.close()

@api_bp.route('/generate', methods=['POST'])
def generate():
    """批量生成图片API"""
    db = next(get_db())
    try:
        data = request.json
        
        # 验证请求参数
        prompts = data.get('prompts', [])
        if not isinstance(prompts, list) or len(prompts) == 0:
            return jsonify({'success': False, 'error': '提示词列表不能为空'}), 400
        
        # 验证每个提示词项
        for p in prompts:
            if not p.get('prompt') or not p.get('count') or not isinstance(p['count'], int) or p['count'] <= 0:
                return jsonify({'success': False, 'error': '提示词格式错误，每个提示词项必须包含prompt和count字段，且count必须为正整数'}), 400
        
        # 获取图片尺寸
        width = int(data.get('width', config.DEFAULT_WIDTH))
        height = int(data.get('height', config.DEFAULT_HEIGHT))
        
        # 确保尺寸在合理范围内
        width = max(config.MIN_WIDTH, min(config.MAX_WIDTH, width))
        height = max(config.MIN_HEIGHT, min(config.MAX_HEIGHT, height))
        
        # 检查ComfyUI接口是否可用
        if not generator.check_comfyui_availability():
            return jsonify({'success': False, 'error': '无法连接到服务器，请检查网络连接或ComfyUI服务是否正常运行'}), 503
        
        # 生成唯一请求ID
        request_id = str(uuid.uuid4())
        logger.info(f"收到生成请求 {request_id}，图片尺寸: {width}x{height}")
        
        # 计算总批量数量
        total_batch_size = sum(p['count'] for p in prompts)
        
        # 创建生成记录
        generation_record = GenerationRecord(
            id=request_id,
            prompt=str(prompts),  # 保存原始JSON字符串
            batch_size=total_batch_size,
            status='pending',
            created_at=datetime.utcnow()
        )
        db.add(generation_record)
        db.commit()
        
        # 先尝试同步生成，超时时间使用配置中的MAX_GENERATION_TIME
        sync_result = _sync_generate_images(prompts, width, height, request_id, timeout=config.MAX_GENERATION_TIME)
        
        if sync_result:
            # 同步生成成功，直接返回结果
            return jsonify({
                'success': True,
                'results': sync_result['results'],
                'batch_size': sync_result['batch_size'],
                'request_id': sync_result['request_id']
            })
        else:
            # 同步生成超时或失败，切换到异步生成
            logger.info(f"同步生成超时或失败，切换到异步生成")
            
            # 启动异步生成线程
            thread = threading.Thread(
                target=_async_generate_images,
                args=(prompts, width, height, request_id)
            )
            thread.daemon = True
            thread.start()
            
            # 立即返回，不等待生成完成，提示用户到历史查询结果
            return jsonify({
                'success': True,
                'message': '图片生成任务已提交，请到历史查询中查看生成结果',
                'request_id': request_id,
                'batch_size': total_batch_size
            }), 202
    except ValueError as e:
        logger.error(f"验证错误: {e}")
        return jsonify({'success': False, 'error': str(e)}), 400
    except Exception as e:
        logger.error(f"生成过程中出错: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
    finally:
        db.close()

@api_bp.route('/download-batch', methods=['POST'])
def download_batch():
    """批量下载图片API"""
    try:
        data = request.json
        
        # 获取要下载的图片列表
        images = data.get('images', [])
        if not isinstance(images, list) or not images:
            return jsonify({'success': False, 'error': '图片列表不能为空'}), 400
        
        # 简单验证每个图片项
        for image in images:
            if not image.get('url') or not image.get('filename'):
                return jsonify({'success': False, 'error': '图片格式错误，每个图片项必须包含url和filename字段'}), 400
        
        # 由于浏览器安全限制，我们无法直接返回多个文件
        # 所以我们返回图片列表，让前端处理下载
        return jsonify({
            'success': True,
            'message': '批量下载请求已处理，前端将开始下载图片',
            'images': images
        })
    except Exception as e:
        logger.error(f"批量下载处理失败: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500

@api_bp.route('/history', methods=['GET'])
def get_history():
    """获取生成历史记录API，支持分页"""
    db = next(get_db())
    try:
        # 获取分页参数
        page = request.args.get('page', 1, type=int)
        page_size = request.args.get('page_size', 5, type=int)
        
        # 计算偏移量
        offset = (page - 1) * page_size
        
        # 从数据库获取历史记录，按创建时间倒序排列，支持分页
        from sqlalchemy import desc
        
        # 获取总记录数
        total = db.query(GenerationRecord).count()
        
        # 获取分页数据
        records = db.query(GenerationRecord) \
            .order_by(desc(GenerationRecord.created_at)) \
            .offset(offset) \
            .limit(page_size) \
            .all()
        
        # 构建响应数据
        history = []
        for record in records:
            # 构建图片列表
            images = []
            for image in record.images:
                images.append({
                    'filename': image.filename,
                    'path': image.path,
                    'url': image.url
                })
            
            # 构建历史记录项
            history_item = {
                'id': record.id,
                'created_at': record.created_at.strftime('%Y-%m-%d %H:%M:%S'),
                'images': images,
                'prompt': record.prompt,
                'batch_size': record.batch_size,
                'status': record.status,
                'error_message': record.error_message
            }
            history.append(history_item)
        
        return jsonify({
            'success': True,
            'history': history,
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        })
    except Exception as e:
        logger.error(f"获取历史记录时出错: {e}")
        return jsonify({'success': False, 'error': '获取历史记录失败'}), 500

@api_bp.route('/history/<string:record_id>', methods=['DELETE'])
def delete_history(record_id):
    """删除历史记录API"""
    db = next(get_db())
    try:
        logger.info(f"删除历史记录请求，ID: {record_id}")
        
        # 查找要删除的记录
        record = db.query(GenerationRecord).filter(GenerationRecord.id == record_id).first()
        if not record:
            return jsonify({'success': False, 'error': '记录不存在'}), 404
        
        # 删除相关的图片文件
        import os
        
        for image in record.images:
            try:
                # 使用image.path字段获取完整的文件路径
                if os.path.exists(image.path):
                    os.remove(image.path)
                    logger.info(f"已删除图片文件: {image.path}")
                else:
                    logger.warning(f"图片文件不存在: {image.path}")
            except Exception as e:
                logger.error(f"删除图片文件失败 {image.path}: {e}")
                # 继续删除其他图片，不要因为一个文件删除失败而中断
                continue
        
        # 删除记录（级联删除关联的图片记录）
        db.delete(record)
        db.commit()
        
        # 删除空的输出目录
        try:
            from app.config import Config
            config = Config()
            record_dir = os.path.join(config.OUTPUT_DIR, record_id)
            if os.path.exists(record_dir) and not os.listdir(record_dir):
                os.rmdir(record_dir)
                logger.info(f"已删除空目录: {record_dir}")
        except Exception as e:
            logger.error(f"删除目录失败 {record_dir}: {e}")
        
        logger.info(f"成功删除历史记录，ID: {record_id}")
        return jsonify({'success': True, 'message': '记录删除成功'})
    except Exception as e:
        logger.error(f"删除历史记录时出错: {e}")
        db.rollback()
        return jsonify({'success': False, 'error': '删除记录失败'}), 500

@api_bp.route('/models', methods=['GET'])
def get_models():
    """获取ComfyUI可用模型列表API"""
    try:
        # 检查是否初始化了生成器
        if not generator:
            return jsonify({'success': False, 'error': '生成器未初始化'}), 500
        
        # 获取可用模型列表
        models = generator.get_available_models()
        
        return jsonify({
            'success': True,
            'models': models
        })
    except Exception as e:
        logger.error(f"获取模型列表时出错: {e}")
        return jsonify({'success': False, 'error': str(e)}), 500
