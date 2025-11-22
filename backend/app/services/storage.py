import os
from typing import Optional, Dict, Any
from datetime import datetime
import aiofiles
import logging

from app.core.config import settings

logger = logging.getLogger(__name__)

class StorageService:
    """文件存储服务"""
    
    def __init__(self, base_path: str = "uploads"):
        self.base_path = base_path
        self.logger = logger
        
        # 创建基础目录
        os.makedirs(base_path, exist_ok=True)
        os.makedirs(os.path.join(base_path, "images"), exist_ok=True)
        os.makedirs(os.path.join(base_path, "videos"), exist_ok=True)
        os.makedirs(os.path.join(base_path, "thumbnails"), exist_ok=True)
    
    async def save_file(self, file_content: bytes, filename: str, folder: str = "images") -> Dict[str, Any]:
        """保存文件"""
        try:
            # 生成唯一文件名
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            unique_filename = f"{timestamp}_{filename}"
            
            # 构建文件路径
            folder_path = os.path.join(self.base_path, folder)
            file_path = os.path.join(folder_path, unique_filename)
            
            # 保存文件
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            file_info = {
                "filename": unique_filename,
                "original_filename": filename,
                "file_path": file_path,
                "file_size": len(file_content),
                "folder": folder,
                "created_at": datetime.now().isoformat()
            }
            
            self.logger.info(f"File saved successfully", file_info=file_info)
            return file_info
            
        except Exception as e:
            self.logger.error(f"Save file error: {e}")
            raise Exception(f"保存文件失败: {str(e)}")
    
    async def delete_file(self, file_path: str) -> bool:
        """删除文件"""
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
                self.logger.info(f"File deleted", file_path=file_path)
                return True
            else:
                self.logger.warning(f"File not found", file_path=file_path)
                return False
                
        except Exception as e:
            self.logger.error(f"Delete file error: {e}")
            return False
    
    def get_file_info(self, file_path: str) -> Optional[Dict[str, Any]]:
        """获取文件信息"""
        try:
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            
            return {
                "file_path": file_path,
                "file_size": stat.st_size,
                "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat()
            }
            
        except Exception as e:
            self.logger.error(f"Get file info error: {e}")
            return None
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """获取存储统计信息"""
        try:
            total_size = 0
            file_count = 0
            
            for root, dirs, files in os.walk(self.base_path):
                for file in files:
                    file_path = os.path.join(root, file)
                    try:
                        stat = os.stat(file_path)
                        total_size += stat.st_size
                        file_count += 1
                    except OSError:
                        continue
            
            return {
                "total_files": file_count,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "base_path": self.base_path
            }
            
        except Exception as e:
            self.logger.error(f"Get storage stats error: {e}")
            return {"error": str(e)}
    
    def generate_file_url(self, filename: str, folder: str = "images") -> str:
        """生成文件访问URL"""
        # 这里可以根据需要生成CDN URL或本地URL
        if settings.CDN_BASE_URL:
            return f"{settings.CDN_BASE_URL}/{folder}/{filename}"
        else:
            return f"/uploads/{folder}/{filename}"
    
    async def create_thumbnail(self, image_content: bytes, filename: str, max_size: tuple = (300, 300)) -> Optional[str]:
        """创建缩略图"""
        try:
            from PIL import Image
            import io
            
            # 打开图片
            image = Image.open(io.BytesIO(image_content))
            
            # 转换为RGB模式
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')
            
            # 创建缩略图
            image.thumbnail(max_size, Image.Resampling.LANCZOS)
            
            # 生成缩略图文件名
            name, ext = os.path.splitext(filename)
            thumbnail_filename = f"{name}_thumb.jpg"
            
            # 保存缩略图
            thumbnail_path = os.path.join(self.base_path, "thumbnails", thumbnail_filename)
            
            # 将图片保存为字节
            output = io.BytesIO()
            image.save(output, format='JPEG', quality=85)
            thumbnail_content = output.getvalue()
            
            # 保存文件
            async with aiofiles.open(thumbnail_path, 'wb') as f:
                await f.write(thumbnail_content)
            
            self.logger.info(f"Thumbnail created", thumbnail_path=thumbnail_path)
            return thumbnail_path
            
        except Exception as e:
            self.logger.error(f"Create thumbnail error: {e}")
            return None