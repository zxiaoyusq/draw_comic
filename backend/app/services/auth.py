import os
import uuid
from datetime import datetime, timedelta
from typing import Optional, Dict, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_, desc
import structlog

from app.models import User, SMSCode, UserToken
from app.core.config import settings
from app.utils.logger import get_logger

logger = get_logger(__name__)

class AuthService:
    def __init__(self, db: AsyncSession):
        self.db = db
    
    async def send_sms_code(self, phone: str) -> Dict[str, Any]:
        """发送短信验证码"""
        try:
            # 生成6位验证码
            code = str(uuid.uuid4().int)[:6]
            
            # 保存验证码到数据库
            sms_code = SMSCode(
                phone=phone,
                code=code,
                expires_at=datetime.now() + timedelta(minutes=5),
                created_at=datetime.now()
            )
            
            self.db.add(sms_code)
            await self.db.commit()
            
            # 这里应该调用实际的短信服务API
            # 目前只是模拟发送成功
            logger.info(f"SMS code sent to {phone}", code=code)
            
            return {
                "message": "验证码已发送",
                "phone": phone,
                "expires_in": 300  # 5分钟
            }
            
        except Exception as e:
            logger.error(f"Send SMS code error: {e}")
            await self.db.rollback()
            raise Exception(f"发送验证码失败: {str(e)}")
    
    async def register_user(self, user_data) -> Dict[str, Any]:
        """用户注册"""
        try:
            # 验证短信验证码
            result = await self.db.execute(
                select(SMSCode)
                .where(and_(
                    SMSCode.phone == user_data.phone,
                    SMSCode.code == user_data.verification_code,
                    SMSCode.is_used == False,
                    SMSCode.expires_at > datetime.now()
                ))
                .order_by(desc(SMSCode.created_at))
            )
            sms_record = result.scalar_one_or_none()
            
            if not sms_record:
                raise ValueError("验证码无效或已过期")
            
            # 标记验证码为已使用
            sms_record.is_used = True
            sms_record.used_at = datetime.now()
            
            # 检查用户是否已存在
            result = await self.db.execute(
                select(User).where(User.phone == user_data.phone)
            )
            existing_user = result.scalar_one_or_none()
            
            if existing_user:
                raise ValueError("用户已存在，请直接登录")
            
            # 创建新用户
            user = User(
                phone=user_data.phone,
                password_hash=self._hash_password(user_data.password),
                nickname=user_data.nickname or f"用户{user_data.phone[-4:]}",
                avatar_url=user_data.avatar_url,
                created_at=datetime.now()
            )
            
            self.db.add(user)
            await self.db.flush()  # 获取用户ID
            
            # 生成访问令牌和刷新令牌
            access_token = self._create_access_token(user.id)
            refresh_token = self._create_refresh_token(user.id)
            
            # 保存刷新令牌
            user_token = UserToken(
                user_id=user.id,
                token=refresh_token,
                expires_at=datetime.now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                created_at=datetime.now()
            )
            
            self.db.add(user_token)
            await self.db.commit()
            
            logger.info(f"User registered successfully", user_id=user.id, phone=user.phone)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                "user": {
                    "id": user.id,
                    "phone": user.phone,
                    "nickname": user.nickname,
                    "avatar_url": user.avatar_url,
                    "created_at": user.created_at.isoformat()
                }
            }
            
        except ValueError as e:
            await self.db.rollback()
            raise e
        except Exception as e:
            logger.error(f"Register user error: {e}")
            await self.db.rollback()
            raise Exception(f"注册失败: {str(e)}")
    
    def _hash_password(self, password: str) -> str:
        """密码哈希"""
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        return pwd_context.hash(password)
    
    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        """验证密码"""
        from passlib.context import CryptContext
        pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")
        return pwd_context.verify(plain_password, hashed_password)
    
    async def login_user(self, login_data) -> Dict[str, Any]:
        """用户登录（使用密码）"""
        try:
            # 查找用户
            result = await self.db.execute(
                select(User).where(User.phone == login_data.phone)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError("用户不存在")
            
            # 验证密码
            if not user.password_hash or not self._verify_password(login_data.sms_code, user.password_hash):
                raise ValueError("密码错误")
            
            # 生成访问令牌和刷新令牌
            access_token = self._create_access_token(user.id)
            refresh_token = self._create_refresh_token(user.id)
            
            # 保存刷新令牌
            user_token = UserToken(
                user_id=user.id,
                token=refresh_token,
                expires_at=datetime.now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                created_at=datetime.now()
            )
            
            self.db.add(user_token)
            await self.db.commit()
            
            logger.info(f"User logged in successfully", user_id=user.id, phone=user.phone)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                "user": {
                    "id": user.id,
                    "phone": user.phone,
                    "nickname": user.nickname,
                    "avatar_url": user.avatar_url,
                    "created_at": user.created_at.isoformat()
                }
            }
            
        except ValueError as e:
            await self.db.rollback()
            raise e
        except Exception as e:
            logger.error(f"Login user error: {e}")
            await self.db.rollback()
            raise Exception(f"登录失败: {str(e)}")
    
    async def login_with_sms(self, phone: str, sms_code: str) -> Dict[str, Any]:
        """使用短信验证码登录"""
        try:
            # 验证验证码
            result = await self.db.execute(
                select(SMSCode)
                .where(and_(
                    SMSCode.phone == phone,
                    SMSCode.code == sms_code,
                    SMSCode.is_used == False,
                    SMSCode.expires_at > datetime.now()
                ))
                .order_by(desc(SMSCode.created_at))
            )
            sms_record = result.scalar_one_or_none()
            
            if not sms_record:
                raise ValueError("验证码无效或已过期")
            
            # 标记验证码为已使用
            sms_record.is_used = True
            sms_record.used_at = datetime.now()
            
            # 查找或创建用户
            result = await self.db.execute(
                select(User).where(User.phone == phone)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                # 创建新用户
                user = User(
                    phone=phone,
                    nickname=f"用户{phone[-4:]}",
                    created_at=datetime.now()
                )
                self.db.add(user)
                await self.db.flush()  # 获取用户ID
            
            # 生成访问令牌
            access_token = self._create_access_token(user.id)
            refresh_token = self._create_refresh_token(user.id)
            
            # 保存刷新令牌
            user_token = UserToken(
                user_id=user.id,
                token=refresh_token,
                expires_at=datetime.now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
                created_at=datetime.now()
            )
            self.db.add(user_token)
            
            await self.db.commit()
            
            logger.info(f"User logged in successfully", user_id=user.id, phone=phone)
            
            return {
                "access_token": access_token,
                "refresh_token": refresh_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60,
                "user": {
                    "id": user.id,
                    "phone": user.phone,
                    "nickname": user.nickname,
                    "avatar_url": user.avatar_url,
                    "created_at": user.created_at.isoformat()
                }
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Login with SMS error: {e}")
            await self.db.rollback()
            raise Exception(f"登录失败: {str(e)}")
    
    def _create_access_token(self, user_id: int) -> str:
        """创建访问令牌"""
        from jose import jwt
        
        payload = {
            "sub": str(user_id),
            "exp": datetime.now() + timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES),
            "type": "access"
        }
        
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    def _create_refresh_token(self, user_id: int) -> str:
        """创建刷新令牌"""
        from jose import jwt
        
        payload = {
            "sub": str(user_id),
            "exp": datetime.now() + timedelta(days=settings.REFRESH_TOKEN_EXPIRE_DAYS),
            "type": "refresh"
        }
        
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
    
    async def refresh_access_token(self, refresh_token: str) -> Dict[str, Any]:
        """刷新访问令牌"""
        try:
            from jose import jwt, JWTError
            
            # 验证刷新令牌
            payload = jwt.decode(refresh_token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            
            if payload.get("type") != "refresh":
                raise ValueError("Invalid token type")
            
            user_id = int(payload.get("sub"))
            
            # 检查令牌是否在数据库中
            result = await self.db.execute(
                select(UserToken)
                .where(and_(
                    UserToken.token == refresh_token,
                    UserToken.expires_at > datetime.now()
                ))
            )
            token_record = result.scalar_one_or_none()
            
            if not token_record:
                raise ValueError("Invalid refresh token")
            
            # 获取用户信息
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError("User not found")
            
            # 生成新的访问令牌
            new_access_token = self._create_access_token(user_id)
            
            logger.info(f"Access token refreshed", user_id=user_id)
            
            return {
                "access_token": new_access_token,
                "token_type": "bearer",
                "expires_in": settings.ACCESS_TOKEN_EXPIRE_MINUTES * 60
            }
            
        except JWTError:
            raise ValueError("Invalid refresh token")
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Refresh token error: {e}")
            raise Exception(f"刷新令牌失败: {str(e)}")
    
    async def get_user_by_token(self, token: str) -> Optional[User]:
        """通过令牌获取用户"""
        try:
            from jose import jwt, JWTError
            
            # 验证令牌
            payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
            
            if payload.get("type") != "access":
                return None
            
            user_id = int(payload.get("sub"))
            
            # 获取用户信息
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            return user
            
        except (JWTError, ValueError):
            return None
    
    async def update_user_profile(self, user_id: int, nickname: Optional[str] = None, avatar_url: Optional[str] = None) -> Dict[str, Any]:
        """更新用户资料"""
        try:
            # 获取用户
            result = await self.db.execute(
                select(User).where(User.id == user_id)
            )
            user = result.scalar_one_or_none()
            
            if not user:
                raise ValueError("用户不存在")
            
            # 更新资料
            if nickname is not None:
                user.nickname = nickname
            
            if avatar_url is not None:
                user.avatar_url = avatar_url
            
            user.updated_at = datetime.now()
            
            await self.db.commit()
            
            logger.info(f"User profile updated", user_id=user_id)
            
            return {
                "id": user.id,
                "phone": user.phone,
                "nickname": user.nickname,
                "avatar_url": user.avatar_url,
                "updated_at": user.updated_at.isoformat()
            }
            
        except ValueError as e:
            raise e
        except Exception as e:
            logger.error(f"Update user profile error: {e}")
            await self.db.rollback()
            raise Exception(f"更新用户资料失败: {str(e)}")
    
    async def logout(self, refresh_token: str) -> None:
        """用户登出"""
        try:
            # 删除刷新令牌
            result = await self.db.execute(
                select(UserToken).where(UserToken.token == refresh_token)
            )
            token_record = result.scalar_one_or_none()
            
            if token_record:
                await self.db.delete(token_record)
                await self.db.commit()
                
                logger.info(f"User logged out", user_id=token_record.user_id)
            
        except Exception as e:
            logger.error(f"Logout error: {e}")
            await self.db.rollback()
            raise Exception(f"登出失败: {str(e)}")