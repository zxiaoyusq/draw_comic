#!/usr/bin/env python3
"""测试大模型API连接"""

import asyncio
import os
import sys

# 添加backend目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backend'))

from app.core.config import settings
from app.services.llm_service import llm_service

async def test_llm_connection():
    """测试大模型连接"""
    try:
        print(f"测试大模型连接...")
        print(f"配置信息: {llm_service.get_model_info()}")
        
        # 测试简单的文本生成
        response = await llm_service.generate_response(
            "你好，请介绍一下你自己。",
            system_message="你是一个友好的AI助手。"
        )
        
        print(f"响应成功: {response[:100]}...")
        return True
        
    except Exception as e:
        print(f"大模型连接失败: {str(e)}")
        return False

async def test_image_analysis():
    """测试图像分析功能"""
    try:
        from app.services.ai_service import AIAnalysisService
        
        # 创建AI分析服务
        ai_service = AIAnalysisService(
            api_key=settings.LLM_API_KEY,
            model_name=settings.LLM_MODEL_NAME,
            base_url=settings.LLM_BASE_URL
        )
        
        print(f"测试图像分析服务...")
        
        # 创建一个更真实的儿童绘画风格图像
        from PIL import Image, ImageDraw
        import io
        
        # 创建一个儿童绘画风格的图像
        img = Image.new('RGB', (200, 200), color='white')
        draw = ImageDraw.Draw(img)
        
        # 画一个简单的房子
        draw.rectangle([50, 100, 150, 180], fill='blue', outline='black', width=3)
        draw.polygon([(50, 100), (100, 50), (150, 100)], fill='red', outline='black', width=3)
        draw.rectangle([90, 130, 110, 150], fill='brown', outline='black', width=2)
        
        # 画太阳
        draw.ellipse([10, 10, 50, 50], fill='yellow', outline='orange', width=2)
        
        # 画一些草
        for i in range(0, 200, 20):
            draw.line([i, 180, i, 190], fill='green', width=2)
        
        img_buffer = io.BytesIO()
        img.save(img_buffer, format='PNG')
        img_data = img_buffer.getvalue()
        
        # 测试分析
        result = ai_service.analyze_drawing(img_data, child_age=5)
        
        print(f"图像分析成功: {result}")
        return True
        
    except Exception as e:
        print(f"图像分析失败: {str(e)}")
        import traceback
        traceback.print_exc()
        return False

if __name__ == "__main__":
    print("=== 测试大模型服务 ===")
    
    # 测试1: 基本连接
    success1 = asyncio.run(test_llm_connection())
    
    print("\n=== 测试图像分析 ===")
    
    # 测试2: 图像分析
    success2 = asyncio.run(test_image_analysis())
    
    if success1 and success2:
        print("\n✅ 所有测试通过！")
    else:
        print("\n❌ 测试失败，请检查配置和网络连接。")