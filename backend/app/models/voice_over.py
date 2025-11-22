from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Numeric
from sqlalchemy.orm import relationship
from sqlalchemy.sql import func
from app.core.database import Base

class VoiceOver(Base):
    __tablename__ = "voice_overs"
    
    id = Column(Integer, primary_key=True, index=True)
    story_script_id = Column(Integer, ForeignKey("story_scripts.id"), nullable=False)
    text = Column(Text, nullable=False)  # 原始文本
    audio_url = Column(String(500), nullable=True)  # 音频文件URL
    voice_type = Column(String(50), nullable=True)  # 声音类型，如 "child", "adult", "cartoon"
    language = Column(String(10), nullable=True, default="zh-CN")
    speed = Column(Numeric(3, 2), nullable=True, default=1.0)  # 语速
    pitch = Column(Numeric(3, 2), nullable=True, default=1.0)  # 音调
    volume = Column(Numeric(3, 2), nullable=True, default=1.0)  # 音量
    duration = Column(Numeric(8, 3), nullable=True)  # 音频时长(秒)
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
