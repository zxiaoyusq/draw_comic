from pydantic import BaseModel, Field
from typing import Optional, List, Dict, Any
from datetime import datetime

class BaseResponse(BaseModel):
    message: str = Field(..., description="响应消息")
    data: Optional[Any] = Field(None, description="响应数据")

class ErrorResponse(BaseModel):
    detail: str = Field(..., description="错误详情")
    error_code: Optional[str] = Field(None, description="错误代码")

class UserLogin(BaseModel):
    phone: str = Field(..., description="手机号", pattern=r"^1[3-9]\d{9}$")
    sms_code: str = Field(..., description="短信验证码", min_length=4, max_length=6)

class UserCreate(BaseModel):
    phone: str = Field(..., description="手机号", pattern=r"^1[3-9]\d{9}$")
    verification_code: str = Field(..., description="短信验证码", min_length=4, max_length=6)
    password: str = Field(..., description="密码", min_length=6, max_length=20)
    nickname: Optional[str] = Field(None, description="昵称", max_length=50)
    avatar_url: Optional[str] = Field(None, description="头像URL")

class UserResponse(BaseModel):
    id: int
    phone: str
    nickname: Optional[str]
    avatar_url: Optional[str]
    created_at: datetime

class ChildCreate(BaseModel):
    name: str = Field(..., description="孩子姓名", min_length=1, max_length=50)
    age: int = Field(..., description="孩子年龄", ge=1, le=18)
    gender: str = Field(..., description="性别", pattern=r"^(male|female)$")
    interests: Optional[str] = Field(None, description="兴趣爱好")

class ChildResponse(BaseModel):
    id: int
    name: str
    age: int
    gender: str
    interests: Optional[str]
    created_at: datetime

class DrawingCreate(BaseModel):
    title: str = Field(..., description="作品标题", min_length=1, max_length=100)
    child_id: Optional[int] = Field(None, description="孩子ID")
    description: Optional[str] = Field(None, description="作品描述", max_length=500)

class FileUploadResponse(BaseModel):
    filename: str
    file_path: str
    file_size: int
    thumbnail_path: Optional[str]
    upload_time: datetime

class DrawingResponse(BaseModel):
    id: int
    title: str
    file_path: str
    thumbnail_path: Optional[str]
    description: Optional[str]
    status: str
    child: Optional[ChildResponse]
    created_at: datetime

class CharacterInfo(BaseModel):
    name: str
    description: str
    personality: str
    appearance: List[str]
    emotions: List[str]

class SceneInfo(BaseModel):
    setting: str
    time_of_day: str
    mood: str
    key_elements: List[str]
    background_description: str

class AIAnalysisResponse(BaseModel):
    id: int
    analysis_type: str
    result_data: Dict[str, Any]
    status: str
    created_at: datetime

class StoryScene(BaseModel):
    scene_number: int
    narration: str
    dialogue: List[str]
    visual_description: str
    characters: List[str]

class StoryScriptResponse(BaseModel):
    id: int
    content: Dict[str, Any]
    style: Optional[str]
    tone: Optional[str]
    status: str
    created_at: datetime

class AnimationFrame(BaseModel):
    frame_number: int
    description: str
    character_positions: List[Dict[str, Any]]
    background_elements: List[str]
    transition: str
    duration: float

class AnimationSequenceResponse(BaseModel):
    scene_id: int
    frames: List[AnimationFrame]
    total_duration: float
    key_actions: List[str]

class VoiceOverSegment(BaseModel):
    text: str
    timing: float
    duration: float
    emotion: str
    character: Optional[str]

class TaskStatus(BaseModel):
    task_id: str
    status: str  # pending, processing, completed, failed
    progress: int = Field(0, description="进度百分比")
    message: Optional[str] = None
    result: Optional[Dict[str, Any]] = None
    created_at: datetime
    updated_at: Optional[datetime] = None

class PaginationResponse(BaseModel):
    items: List[Any]
    total: int
    page: int
    page_size: int
    total_pages: int