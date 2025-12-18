#!/usr/bin/env python3
"""
生成假数据脚本，用于测试历史查询功能
"""

import os
import sys
import uuid
from datetime import datetime, timedelta
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加当前目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# 导入数据库模型
from app.models import Base, GenerationRecord, GeneratedImage

# 数据库配置
DATABASE_URL = "sqlite:///./comfyui_batch.db"

# 创建数据库引擎和会话
engine = create_engine(DATABASE_URL, connect_args={"check_same_thread": False})
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def generate_fake_data(num_records=5):
    """生成假数据"""
    # 创建数据库表（如果不存在）
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    try:
        # 假提示词列表
        fake_prompts = [
            "a beautiful landscape with mountains and river",
            "a cute cat sitting on a windowsill",
            "a futuristic city skyline at night",
            "a peaceful forest with sunlight through trees",
            "a delicious pizza with various toppings",
            "a beautiful sunset over the ocean",
            "a magical unicorn in a meadow",
            "a cozy cabin in the woods",
            "a majestic eagle flying in the sky",
            "a colorful butterfly garden"
        ]
        
        print(f"开始生成 {num_records} 条假数据...")
        
        for i in range(num_records):
            # 生成唯一请求ID
            request_id = str(uuid.uuid4())
            
            # 随机选择一个提示词
            from random import choice, randint
            prompt = choice(fake_prompts)
            batch_size = randint(1, 4)  # 随机批量大小 1-4
            
            # 随机生成时间（过去7天内）
            created_at = datetime.utcnow() - timedelta(days=randint(0, 6), hours=randint(0, 23), minutes=randint(0, 59))
            completed_at = created_at + timedelta(minutes=randint(1, 10))
            
            # 创建生成记录
            record = GenerationRecord(
                id=request_id,
                prompt=prompt,
                batch_size=batch_size,
                status='success',
                created_at=created_at,
                completed_at=completed_at
            )
            
            # 创建假图片
            images = []
            for j in range(batch_size):
                # 创建假图片路径和URL
                filename = f"image_{j}.png"
                path = f"output/{request_id}/{filename}"
                url = f"/output/{request_id}/{filename}"
                
                # 创建图片记录
                image = GeneratedImage(
                    filename=filename,
                    path=path,
                    url=url,
                    index=j,
                    record_id=request_id
                )
                images.append(image)
            
            # 添加图片到记录
            record.images = images
            
            # 保存到数据库
            db.add(record)
            
            print(f"生成记录 {i+1}/{num_records}: ID={request_id[:8]}..., 提示词='{prompt[:30]}...', 图片数量={batch_size}")
        
        # 提交事务
        db.commit()
        print(f"成功生成 {num_records} 条假数据！")
        
    except Exception as e:
        print(f"生成假数据时出错: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    # 从命令行参数获取记录数量，默认为5
    import argparse
    parser = argparse.ArgumentParser(description="生成假数据用于测试历史查询功能")
    parser.add_argument("-n", "--num", type=int, default=5, help="生成的记录数量，默认为5")
    args = parser.parse_args()
    
    generate_fake_data(args.num)
