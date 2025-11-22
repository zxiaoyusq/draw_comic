import os
import uuid
from typing import Optional, Dict, Any
from datetime import datetime
import aiofiles
import logging
from PIL import Image
import io

logger = logging.getLogger(__name__)

class FileUploadService:
    def __init__(self, upload_dir: str = "uploads"):
        self.upload_dir = upload_dir
        self.allowed_extensions = {'.jpg', '.jpeg', '.png', '.gif', '.bmp', '.webp'}
        self.max_file_size = 10 * 1024 * 1024  # 10MB
        self.thumbnail_size = (300, 300)
        
        # Create upload directory if it doesn't exist
        os.makedirs(upload_dir, exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "thumbnails"), exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "animations"), exist_ok=True)
        os.makedirs(os.path.join(upload_dir, "videos"), exist_ok=True)
    
    def validate_file(self, filename: str, file_size: int) -> bool:
        """Validate file type and size"""
        # Check file extension
        file_ext = os.path.splitext(filename)[1].lower()
        if file_ext not in self.allowed_extensions:
            logger.warning(f"Invalid file type: {file_ext}")
            return False
        
        # Check file size
        if file_size > self.max_file_size:
            logger.warning(f"File too large: {file_size} bytes")
            return False
        
        return True
    
    def generate_filename(self, original_filename: str, prefix: str = "") -> str:
        """Generate unique filename"""
        file_ext = os.path.splitext(original_filename)[1].lower()
        unique_id = str(uuid.uuid4())
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        if prefix:
            return f"{prefix}_{timestamp}_{unique_id}{file_ext}"
        else:
            return f"{timestamp}_{unique_id}{file_ext}"
    
    async def save_upload_file(self, file_content: bytes, filename: str, prefix: str = "") -> Dict[str, Any]:
        """Save uploaded file and create thumbnail"""
        try:
            # Generate unique filename
            new_filename = self.generate_filename(filename, prefix)
            file_path = os.path.join(self.upload_dir, new_filename)
            
            # Save file
            async with aiofiles.open(file_path, 'wb') as f:
                await f.write(file_content)
            
            # Create thumbnail
            thumbnail_path = await self.create_thumbnail(file_content, new_filename)
            
            # Get file info
            file_info = {
                "filename": new_filename,
                "original_filename": filename,
                "file_path": file_path,
                "thumbnail_path": thumbnail_path,
                "file_size": len(file_content),
                "upload_time": datetime.now().isoformat()
            }
            
            logger.info(f"Successfully saved file: {new_filename}")
            return file_info
            
        except Exception as e:
            logger.error(f"Error saving upload file: {str(e)}")
            raise Exception(f"Failed to save upload file: {str(e)}")
    
    async def create_thumbnail(self, image_data: bytes, filename: str) -> str:
        """Create thumbnail for image"""
        try:
            # Open image
            image = Image.open(io.BytesIO(image_data))
            
            # Convert to RGB if necessary
            if image.mode not in ('RGB', 'L'):
                image = image.convert('RGB')
            
            # Create thumbnail
            image.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)
            
            # Save thumbnail
            thumbnail_filename = f"thumb_{filename}"
            thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            
            # Save as JPEG for thumbnails
            if not thumbnail_filename.lower().endswith('.jpg'):
                thumbnail_filename = os.path.splitext(thumbnail_filename)[0] + '.jpg'
                thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            
            image.save(thumbnail_path, 'JPEG', quality=85)
            
            logger.info(f"Created thumbnail: {thumbnail_filename}")
            return thumbnail_path
            
        except Exception as e:
            logger.error(f"Error creating thumbnail: {str(e)}")
            # Return placeholder path if thumbnail creation fails
            return ""
    
    def get_file_info(self, filename: str) -> Optional[Dict[str, Any]]:
        """Get file information"""
        try:
            file_path = os.path.join(self.upload_dir, filename)
            
            if not os.path.exists(file_path):
                return None
            
            stat = os.stat(file_path)
            
            # Check if thumbnail exists
            thumbnail_filename = f"thumb_{filename}"
            thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            if not os.path.splitext(filename)[1].lower().endswith('.jpg'):
                thumbnail_filename = f"thumb_{os.path.splitext(filename)[0]}.jpg"
                thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            
            has_thumbnail = os.path.exists(thumbnail_path)
            
            return {
                "filename": filename,
                "file_path": file_path,
                "file_size": stat.st_size,
                "created_time": datetime.fromtimestamp(stat.st_ctime).isoformat(),
                "modified_time": datetime.fromtimestamp(stat.st_mtime).isoformat(),
                "has_thumbnail": has_thumbnail,
                "thumbnail_path": thumbnail_path if has_thumbnail else None
            }
            
        except Exception as e:
            logger.error(f"Error getting file info: {str(e)}")
            return None
    
    def delete_file(self, filename: str) -> bool:
        """Delete file and its thumbnail"""
        try:
            # Delete main file
            file_path = os.path.join(self.upload_dir, filename)
            if os.path.exists(file_path):
                os.remove(file_path)
                logger.info(f"Deleted file: {filename}")
            
            # Delete thumbnail
            thumbnail_filename = f"thumb_{filename}"
            thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            if not os.path.splitext(filename)[1].lower().endswith('.jpg'):
                thumbnail_filename = f"thumb_{os.path.splitext(filename)[0]}.jpg"
                thumbnail_path = os.path.join(self.upload_dir, "thumbnails", thumbnail_filename)
            
            if os.path.exists(thumbnail_path):
                os.remove(thumbnail_path)
                logger.info(f"Deleted thumbnail: {thumbnail_filename}")
            
            return True
            
        except Exception as e:
            logger.error(f"Error deleting file: {str(e)}")
            return False
    
    def get_storage_stats(self) -> Dict[str, Any]:
        """Get storage statistics"""
        try:
            total_files = 0
            total_size = 0
            file_types = {}
            
            for filename in os.listdir(self.upload_dir):
                file_path = os.path.join(self.upload_dir, filename)
                
                if os.path.isfile(file_path):
                    total_files += 1
                    stat = os.stat(file_path)
                    total_size += stat.st_size
                    
                    # Count by file type
                    file_ext = os.path.splitext(filename)[1].lower()
                    file_types[file_ext] = file_types.get(file_ext, 0) + 1
            
            return {
                "total_files": total_files,
                "total_size_bytes": total_size,
                "total_size_mb": round(total_size / (1024 * 1024), 2),
                "file_types": file_types,
                "upload_directory": self.upload_dir
            }
            
        except Exception as e:
            logger.error(f"Error getting storage stats: {str(e)}")
            return {"error": str(e)}