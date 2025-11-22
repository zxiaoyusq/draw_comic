from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class AIAnalysis(Base):
    __tablename__ = "ai_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    drawing_id = Column(Integer, ForeignKey("drawings.id"), nullable=False, unique=True)
    characters = Column(JSON, nullable=True)  # [{"name": "cat", "position": {"x": 100, "y": 200}}]
    scenes = Column(JSON, nullable=True)  # [{"type": "garden", "description": "美丽的花园"}]
    objects = Column(JSON, nullable=True)  # [{"name": "tree", "confidence": 0.95}]
    colors = Column(JSON, nullable=True)  # [{"color": "red", "percentage": 0.3}]
    style = Column(String(100), nullable=True)  # 绘画风格
    emotions = Column(JSON, nullable=True)  # 情感分析
    analysis_version = Column(String(20), nullable=True)
    processing_time = Column(Numeric(10, 3), nullable=True)  # 处理时间(秒)
    confidence_score = Column(Numeric(5, 4), nullable=True)  # 置信度分数
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    drawing = relationship("Drawing", back_populates="ai_analysis")
