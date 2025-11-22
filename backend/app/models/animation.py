from sqlalchemy import Column, Integer, String, DateTime, Text, Boolean, ForeignKey, JSON, Numeric
from sqlalchemy.sql import func
from app.core.database import Base

class Animation(Base):
    __tablename__ = "animations"
    
    id = Column(Integer, primary_key=True, index=True)
    drawing_id = Column(Integer, ForeignKey("drawings.id"), nullable=False)
    title = Column(String(200), nullable=False)
    description = Column(Text, nullable=True)
    video_url = Column(String(500), nullable=True)
    thumbnail_url = Column(String(500), nullable=True)
    duration = Column(Numeric(8, 2), nullable=True)  # 总时长(秒)
    resolution = Column(String(20), nullable=True)  # 分辨率，如 "1920x1080"
    file_size = Column(Integer, nullable=True)
    format = Column(String(20), nullable=True)  # 视频格式，如 "mp4"
    status = Column(String(20), default="pending")  # pending, processing, completed, failed
    animation_metadata = Column(JSON, nullable=True)  # 元数据，如编码参数等
    created_at = Column(DateTime(timezone=True), server_default=func.now())
    updated_at = Column(DateTime(timezone=True), onupdate=func.now())
