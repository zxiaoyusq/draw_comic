from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List
import structlog

from app.core.database import get_db
from app.core.config import settings
from app.schemas import (
    UserCreate, UserLogin, UserResponse, BaseResponse, ErrorResponse
)
from app.services.auth import AuthService
from app.utils.logger import get_logger

logger = get_logger(__name__)
router = APIRouter(prefix="/auth", tags=["认证"])


@router.post("/register", response_model=BaseResponse)
async def register(user_data: UserCreate, db: AsyncSession = Depends(get_db)):
    """用户注册"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.register_user(user_data)
        
        logger.info(f"User registered successfully", phone=user_data.phone)
        return BaseResponse(message="注册成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Registration failed: {e}", phone=user_data.phone)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Registration error: {e}", phone=user_data.phone)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="注册失败，请稍后重试"
        )


@router.post("/login", response_model=BaseResponse)
async def login(login_data: UserLogin, db: AsyncSession = Depends(get_db)):
    """用户登录"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.login_user(login_data)
        
        logger.info(f"User logged in successfully", phone=login_data.phone)
        return BaseResponse(message="登录成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Login failed: {e}", phone=login_data.phone)
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Login error: {e}", phone=login_data.phone)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="登录失败，请稍后重试"
        )


@router.post("/refresh", response_model=BaseResponse)
async def refresh_token(refresh_token: str, db: AsyncSession = Depends(get_db)):
    """刷新访问令牌"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.refresh_access_token(refresh_token)
        
        logger.info(f"Token refreshed successfully")
        return BaseResponse(message="令牌刷新成功", data=result)
        
    except ValueError as e:
        logger.warning(f"Token refresh failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"Token refresh error: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="令牌刷新失败，请稍后重试"
        )


@router.post("/sms/send", response_model=BaseResponse)
async def send_sms_code(phone: str, db: AsyncSession = Depends(get_db)):
    """发送短信验证码"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.send_sms_code(phone)
        
        logger.info(f"SMS code sent successfully", phone=phone)
        return BaseResponse(message="验证码发送成功", data=result)
        
    except ValueError as e:
        logger.warning(f"SMS send failed: {e}", phone=phone)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"SMS send error: {e}", phone=phone)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="验证码发送失败，请稍后重试"
        )


@router.post("/sms/verify", response_model=BaseResponse)
async def verify_sms_code(phone: str, code: str, db: AsyncSession = Depends(get_db)):
    """验证短信验证码"""
    try:
        auth_service = AuthService(db)
        result = await auth_service.verify_sms_code(phone, code)
        
        logger.info(f"SMS code verified successfully", phone=phone)
        return BaseResponse(message="验证码验证成功", data=result)
        
    except ValueError as e:
        logger.warning(f"SMS verification failed: {e}", phone=phone)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        logger.error(f"SMS verification error: {e}", phone=phone)
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="验证码验证失败，请稍后重试"
        )