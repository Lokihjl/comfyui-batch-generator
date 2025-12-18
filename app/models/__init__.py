from sqlalchemy import Column, Integer, String, DateTime, ForeignKey, Boolean
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship
from datetime import datetime

# 创建基类
Base = declarative_base()

class GenerationRecord(Base):
    """图片生成记录模型"""
    __tablename__ = 'generation_records'
    
    id = Column(String, primary_key=True)  # 使用UUID作为主键
    prompt = Column(String, nullable=False)  # 生成提示词
    batch_size = Column(Integer, nullable=False)  # 批量生成数量
    status = Column(String, nullable=False)  # 生成状态: success, failed, pending
    created_at = Column(DateTime, default=datetime.utcnow)  # 创建时间
    completed_at = Column(DateTime, nullable=True)  # 完成时间
    error_message = Column(String, nullable=True)  # 错误信息（如果有）
    
    # 关系定义
    images = relationship("GeneratedImage", back_populates="record", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<GenerationRecord(id='{self.id}', prompt='{self.prompt[:20]}...', status='{self.status}')>"

class GeneratedImage(Base):
    """生成的图片模型"""
    __tablename__ = 'generated_images'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    filename = Column(String, nullable=False)  # 文件名
    path = Column(String, nullable=False)  # 本地路径
    url = Column(String, nullable=False)  # 访问URL
    index = Column(Integer, nullable=False)  # 图片在批量中的索引
    record_id = Column(String, ForeignKey('generation_records.id'), nullable=False)  # 关联的生成记录ID
    
    # 关系定义
    record = relationship("GenerationRecord", back_populates="images")
    
    def __repr__(self):
        return f"<GeneratedImage(id={self.id}, filename='{self.filename}', record_id='{self.record_id}')>"
