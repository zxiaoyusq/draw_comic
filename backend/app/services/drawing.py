import os
import uuid
from typing import Optional, Dict, Any, List
from datetime import datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
import structlog

from app.models import Drawing, AIAnalysis, StoryScript, Animation, Child
from app.core.config import settings
from app.services.file_service import FileUploadService
from app.services.ai_service import AIAnalysisService, StoryGenerationService
from app.services.animation_service import AnimationGenerationService
from app.utils.logger import get_logger

logger = get_logger(__name__)

class DrawingService:
    def __init__(self, db: AsyncSession):
        self.db = db
        self.file_service = FileUploadService(settings.UPLOAD_DIR)
        self.ai_analysis_service = AIAnalysisService(
            api_key=settings.LLM_API_KEY or settings.OPENAI_API_KEY,
            model_name=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL
        )
        self.story_service = StoryGenerationService(
            api_key=settings.LLM_API_KEY or settings.OPENAI_API_KEY,
            model_name=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL
        )
        self.animation_service = AnimationGenerationService(settings.OPENAI_API_KEY)
    
    async def upload_drawing(
        self,
        file,
        title: str,
        child_id: Optional[int] = None,
        description: Optional[str] = None,
        user_id: Optional[int] = 1  # 临时添加默认用户ID
    ) -> Dict[str, Any]:
        """上传绘画作品"""
        try:
            # 读取文件内容
            content = await file.read()
            
            # 保存文件
            file_info = await self.file_service.save_upload_file(
                content, file.filename, prefix="drawing"
            )
            
            # 创建绘画记录
            drawing = Drawing(
                title=title,
                user_id=user_id,  # 添加用户ID
                image_url=file_info["file_path"],  # 使用image_url字段存储文件路径
                file_size=file_info["file_size"],
                file_format=file_info.get("file_format", "jpg"),  # 添加文件格式
                child_id=child_id,
                description=description,
                status="uploaded",
                created_at=datetime.now()
            )
            
            self.db.add(drawing)
            await self.db.commit()
            await self.db.refresh(drawing)
            
            return {
                "id": drawing.id,
                "title": drawing.title,
                "file_path": drawing.image_url,  # 使用image_url字段返回文件路径
                "status": drawing.status,
                "created_at": drawing.created_at.isoformat()
            }
            
        except Exception as e:
            logger.error(f"Upload drawing error: {e}")
            await self.db.rollback()
            raise Exception(f"上传绘画作品失败: {str(e)}")
    
    async def start_ai_analysis(self, drawing_id: int) -> Dict[str, Any]:
        """启动AI分析"""
        try:
            # 获取绘画作品
            result = await self.db.execute(
                select(Drawing).where(Drawing.id == drawing_id)
            )
            drawing = result.scalar_one_or_none()
            
            if not drawing:
                raise ValueError("绘画作品不存在")
            
            # 获取孩子的年龄
            child_age = 5  # 默认年龄
            if drawing.child_id:
                result = await self.db.execute(
                    select(Child).where(Child.id == drawing.child_id)
                )
                child = result.scalar_one_or_none()
                if child and child.age:
                    child_age = child.age
            
            # 读取图像文件
            with open(drawing.image_url, 'rb') as f:  # 使用image_url字段读取文件路径
                image_data = f.read()
            
            # 执行AI分析
            analysis_result = self.ai_analysis_service.analyze_drawing(image_data, child_age)
            
            # 保存分析结果 - 使用正确的字段名
            ai_analysis = AIAnalysis(
                drawing_id=drawing_id,
                characters=[char.dict() for char in analysis_result.characters],
                scenes=[analysis_result.scene.dict()],
                style="character_scene_analysis",
                created_at=datetime.now()
            )
            
            self.db.add(ai_analysis)
            
            # 更新绘画状态
            drawing.status = "analyzed"
            await self.db.commit()
            
            return {
                "task_id": str(uuid.uuid4()),
                "analysis_id": ai_analysis.id,
                "status": "completed",
                "result": {
                    "characters": [char.dict() for char in analysis_result.characters],
                    "scenes": [analysis_result.scene.dict()],
                    "story_potential": analysis_result.story_potential,
                    "suggested_themes": analysis_result.suggested_themes,
                    "age_appropriateness": analysis_result.age_appropriateness
                }
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"AI analysis error: {e}")
            await self.db.rollback()
            raise Exception(f"AI分析失败: {str(e)}")
    
    async def get_analysis_result(self, drawing_id: int) -> Dict[str, Any]:
        """获取AI分析结果"""
        try:
            # 获取最新的分析结果
            result = await self.db.execute(
                select(AIAnalysis)
                .where(AIAnalysis.drawing_id == drawing_id)
                .order_by(desc(AIAnalysis.created_at))
            )
            analysis = result.scalar_one_or_none()
            
            if not analysis:
                raise ValueError("分析结果不存在")
            
            return {
                "analysis_id": analysis.id,
                "characters": analysis.characters,
                "scenes": analysis.scenes,
                "style": analysis.style,
                "created_at": analysis.created_at.isoformat()
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Get analysis result error: {e}")
            raise Exception(f"获取分析结果失败: {str(e)}")
    
    async def generate_story_script(
        self,
        drawing_id: int,
        style: Optional[str] = None,
        tone: Optional[str] = "fun"
    ) -> Dict[str, Any]:
        """生成故事脚本"""
        try:
            # 获取绘画作品和分析结果
            result = await self.db.execute(
                select(Drawing).where(Drawing.id == drawing_id)
            )
            drawing = result.scalar_one_or_none()
            
            if not drawing:
                raise ValueError("绘画作品不存在")
            
            # 获取AI分析结果
            result = await self.db.execute(
                select(AIAnalysis)
                .where(AIAnalysis.drawing_id == drawing_id)
                .order_by(desc(AIAnalysis.created_at))
            )
            analysis = result.scalar_one_or_none()
            
            if not analysis or analysis.status != "completed":
                raise ValueError("请先完成AI分析")
            
            # 获取孩子的年龄
            child_age = 5  # 默认年龄
            if drawing.child_id:
                result = await self.db.execute(
                    select(Child).where(Child.id == drawing.child_id)
                )
                child = result.scalar_one_or_none()
                if child and child.age:
                    child_age = child.age
            
            # 解析分析结果
            from app.services.ai_service import DrawingAnalysis
            analysis_data = DrawingAnalysis(**analysis.result_data)
            
            # 生成故事
            story_result = self.story_service.generate_story(analysis_data, child_age)
            
            # 保存故事脚本
            story_script = StoryScript(
                drawing_id=drawing_id,
                content=story_result,
                style=style,
                tone=tone,
                status="completed",
                created_at=datetime.now()
            )
            
            self.db.add(story_script)
            
            # 更新绘画状态
            drawing.status = "story_generated"
            await self.db.commit()
            
            return {
                "task_id": str(uuid.uuid4()),
                "story_id": story_script.id,
                "status": "completed",
                "story": story_result
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Generate story script error: {e}")
            await self.db.rollback()
            raise Exception(f"生成故事脚本失败: {str(e)}")
    
    async def get_story_script(self, drawing_id: int) -> Dict[str, Any]:
        """获取故事脚本"""
        try:
            # 获取最新的故事脚本
            result = await self.db.execute(
                select(StoryScript)
                .where(StoryScript.drawing_id == drawing_id)
                .order_by(desc(StoryScript.created_at))
            )
            story = result.scalar_one_or_none()
            
            if not story:
                raise ValueError("故事脚本不存在")
            
            return {
                "story_id": story.id,
                "content": story.content,
                "style": story.style,
                "tone": story.tone,
                "status": story.status,
                "created_at": story.created_at.isoformat()
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Get story script error: {e}")
            raise Exception(f"获取故事脚本失败: {str(e)}")
    
    async def get_user_drawings(
        self,
        page: int = 1,
        page_size: int = 20,
        status: Optional[str] = None
    ) -> Dict[str, Any]:
        """获取用户绘画作品列表"""
        try:
            # 构建查询条件
            query = select(Drawing).order_by(desc(Drawing.created_at))
            
            if status:
                query = query.where(Drawing.status == status)
            
            # 执行分页查询
            offset = (page - 1) * page_size
            result = await self.db.execute(query.limit(page_size).offset(offset))
            drawings = result.scalars().all()
            
            # 获取总数
            count_query = select(Drawing)
            if status:
                count_query = count_query.where(Drawing.status == status)
            
            total_result = await self.db.execute(count_query)
            total = len(total_result.scalars().all())
            
            # 构建响应数据
            items = []
            for drawing in drawings:
                items.append({
                    "id": drawing.id,
                    "title": drawing.title,
                    "thumbnail_path": drawing.thumbnail_path,
                    "status": drawing.status,
                    "description": drawing.description,
                    "created_at": drawing.created_at.isoformat(),
                    "child_name": drawing.child.name if drawing.child else None
                })
            
            return {
                "items": items,
                "total": total,
                "page": page,
                "page_size": page_size,
                "total_pages": (total + page_size - 1) // page_size
            }
            
        except Exception as e:
            logger.error(f"Get user drawings error: {e}")
            raise Exception(f"获取绘画作品列表失败: {str(e)}")
    
    async def get_drawing_detail(self, drawing_id: int) -> Dict[str, Any]:
        """获取绘画作品详情"""
        try:
            # 获取绘画作品
            result = await self.db.execute(
                select(Drawing).where(Drawing.id == drawing_id)
            )
            drawing = result.scalar_one_or_none()
            
            if not drawing:
                raise ValueError("绘画作品不存在")
            
            # 获取相关数据
            analysis_result = await self.db.execute(
                select(AIAnalysis)
                .where(AIAnalysis.drawing_id == drawing_id)
                .order_by(desc(AIAnalysis.created_at))
            )
            analysis = analysis_result.scalar_one_or_none()
            
            story_result = await self.db.execute(
                select(StoryScript)
                .where(StoryScript.drawing_id == drawing_id)
                .order_by(desc(StoryScript.created_at))
            )
            story = story_result.scalar_one_or_none()
            
            return {
                "id": drawing.id,
                "title": drawing.title,
                "file_path": drawing.file_path,
                "thumbnail_path": drawing.thumbnail_path,
                "description": drawing.description,
                "status": drawing.status,
                "created_at": drawing.created_at.isoformat(),
                "analysis": {
                    "id": analysis.id,
                    "result": analysis.result_data,
                    "created_at": analysis.created_at.isoformat()
                } if analysis else None,
                "story": {
                    "id": story.id,
                    "content": story.content,
                    "created_at": story.created_at.isoformat()
                } if story else None,
                "child": {
                    "id": drawing.child.id,
                    "name": drawing.child.name,
                    "age": drawing.child.age
                } if drawing.child else None
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Get drawing detail error: {e}")
            raise Exception(f"获取绘画作品详情失败: {str(e)}")
    
    async def delete_drawing(self, drawing_id: int) -> None:
        """删除绘画作品"""
        try:
            # 获取绘画作品
            result = await self.db.execute(
                select(Drawing).where(Drawing.id == drawing_id)
            )
            drawing = result.scalar_one_or_none()
            
            if not drawing:
                raise ValueError("绘画作品不存在")
            
            # 删除文件
            if drawing.file_path and os.path.exists(drawing.file_path):
                self.file_service.delete_file(drawing.file_name)
            
            # 删除数据库记录
            await self.db.delete(drawing)
            await self.db.commit()
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Delete drawing error: {e}")
            await self.db.rollback()
            raise Exception(f"删除绘画作品失败: {str(e)}")