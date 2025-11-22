from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class StoryScript(Base):
    __tablename__ = "story_scripts"
    
    id = Column(Integer, primary_key=True, index=True)
    drawing_id = Column(Integer, ForeignKey("drawings.id"), nullable=False)
    scene_number = Column(Integer, nullable=False)  # 场景序号
    scene_description = Column(Text, nullable=False)  # 场景描述
    narration = Column(Text, nullable=False)  # 旁白文本
    duration = Column(Numeric(5, 2), nullable=False)  # 持续时间(秒)
    animation_type = Column(String(50), nullable=True)  # 动画类型
    transition = Column(String(50), nullable=True)  # 过渡效果
    background_music = Column(String(200), nullable=True)  # 背景音乐
    sound_effects = Column(JSON, nullable=True)  # 音效列表
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
    
    # 关系
    drawing = relationship("Drawing", back_populates="story_scripts")
