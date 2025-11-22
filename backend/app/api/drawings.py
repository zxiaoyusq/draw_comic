from fastapi import APIRouter, Depends, HTTPException, status, UploadFile, File, Form
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import structlog

from app.core.database import get_db
from app.core.config import settings
from app.schemas import (
    DrawingCreate, DrawingResponse, FileUploadResponse, BaseResponse, TaskStatus
)
from app.services.drawing import DrawingService
from app.services.storage import StorageService
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/drawings", tags=["绘画作品"])


@router.post("/upload", response_model=BaseResponse)
async def upload_drawing(
    file: UploadFile = File(...),
    title: str = Form(...),
    child_id: Optional[int] = Form(None),
    description: Optional[str] = Form(None),
    user_id: Optional[int] = Form(1),  # 临时添加默认用户ID
    db: AsyncSession = Depends(get_db)
):
    """上传绘画作品"""
    try:
        # 验证文件类型
        if not file.content_type or file.content_type not in settings.ALLOWED_IMAGE_TYPES:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="不支持的文件类型"
            )
        
        # 验证文件大小
        if file.size and file.size > settings.MAX_FILE_SIZE:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="文件大小超过限制"
            )
        
        drawing_service = DrawingService(db)
        result = await drawing_service.upload_drawing(
            file=file,
            title=title,
            child_id=child_id,
            description=description,
            user_id=user_id  # 传递用户ID
        )
        
        logger.info(f"Drawing uploaded successfully", drawing_id=result["id"])
        return BaseResponse(message="作品上传成功", data=result)
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Drawing upload error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="作品上传失败，请稍后重试"
        )


@router.post("/{drawing_id}/analyze", response_model=BaseResponse)
async def analyze_drawing(
    drawing_id: int,
    db: AsyncSession = Depends(get_db)
):
    """AI分析绘画作品"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.start_ai_analysis(drawing_id)
        
        logger.info(f"AI analysis started", drawing_id=drawing_id, task_id=result["task_id"])
        return BaseResponse(message="AI分析已启动", data=result)
        
    except ValueError as e:
        logger.warning(f"AI analysis start failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"AI analysis start error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="AI分析启动失败，请稍后重试"
        )


@router.get("/{drawing_id}/analysis", response_model=BaseResponse)
async def get_analysis_result(
    drawing_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取AI分析结果"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.get_analysis_result(drawing_id)
        
        return BaseResponse(message="获取分析结果成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Get analysis result failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Get analysis result error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取分析结果失败，请稍后重试"
        )


@router.post("/{drawing_id}/generate-story", response_model=BaseResponse)
async def generate_story(
    drawing_id: int,
    style: Optional[str] = None,
    tone: Optional[str] = "fun",
    db: AsyncSession = Depends(get_db)
):
    """生成故事脚本"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.generate_story_script(
            drawing_id=drawing_id,
            style=style,
            tone=tone
        )
        
        logger.info(f"Story generation started", drawing_id=drawing_id, task_id=result["task_id"])
        return BaseResponse(message="故事生成已启动", data=result)
        
    except ValueError as e:
        logger.warning(f"Story generation start failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Story generation start error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="故事生成启动失败，请稍后重试"
        )


@router.get("/{drawing_id}/story", response_model=BaseResponse)
async def get_story_script(
    drawing_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取故事脚本"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.get_story_script(drawing_id)
        
        return BaseResponse(message="获取故事脚本成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Get story script failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Get story script error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取故事脚本失败，请稍后重试"
        )


@router.get("/", response_model=BaseResponse)
async def get_user_drawings(
    page: int = 1,
    page_size: int = 20,
    status: Optional[str] = None,
    db: AsyncSession = Depends(get_db)
):
    """获取用户绘画作品列表"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.get_user_drawings(
            page=page,
            page_size=page_size,
            status=status
        )
        
        return BaseResponse(message="获取作品列表成功", data=result)
        
    except Exception as e:
        logger.error(f"Get user drawings error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取作品列表失败，请稍后重试"
        )


@router.get("/{drawing_id}", response_model=BaseResponse)
async def get_drawing_detail(
    drawing_id: int,
    db: AsyncSession = Depends(get_db)
):
    """获取绘画作品详情"""
    try:
        drawing_service = DrawingService(db)
        result = await drawing_service.get_drawing_detail(drawing_id)
        
        return BaseResponse(message="获取作品详情成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Get drawing detail failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Get drawing detail error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="获取作品详情失败，请稍后重试"
        )


@router.delete("/{drawing_id}", response_model=BaseResponse)
async def delete_drawing(
    drawing_id: int,
    db: AsyncSession = Depends(get_db)
):
    """删除绘画作品"""
    try:
        drawing_service = DrawingService(db)
        await drawing_service.delete_drawing(drawing_id)
        
        logger.info(f"Drawing deleted successfully", drawing_id=drawing_id)
        return BaseResponse(message="作品删除成功")
        
    except ValueError as e:
        logger.warning(f"Delete drawing failed: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Delete drawing error: {e}", drawing_id=drawing_id)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="作品删除失败，请稍后重试"
        )