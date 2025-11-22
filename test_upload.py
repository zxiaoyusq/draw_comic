#!/usr/bin/env python3
"""测试文件上传功能"""

import requests
import json

# 测试上传API
def test_upload():
    try:
        # 创建一个真实的PNG图像用于测试
        from PIL import Image, ImageDraw
        import io
        
        # 创建一个简单的儿童绘画风格图像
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
        test_file_content = img_buffer.getvalue()
        
        files = {
            'file': ('test_image.png', test_file_content, 'image/png')
        }
        
        data = {
            'title': '测试绘画作品',
            'description': '测试描述',
            'user_id': '1'
        }
        
        response = requests.post('http://localhost:8001/api/v1/drawings/upload', 
                               files=files, data=data)
        
        print(f"上传测试响应状态: {response.status_code}")
        print(f"响应内容: {response.text}")
        
        if response.status_code == 200:
            result = response.json()
            print(f"✅ 上传成功！drawing_id: {result.get('data', {}).get('id')}")
            return result.get('data', {}).get('id')
        else:
            print(f"❌ 上传失败: {response.text}")
            return None
            
    except Exception as e:
        print(f"测试失败: {str(e)}")
        return None

if __name__ == "__main__":
    print("=== 测试文件上传功能 ===")
    drawing_id = test_upload()
    
    if drawing_id:
        print(f"\n=== 测试AI分析功能 ===")
        try:
            # 测试AI分析
            analyze_response = requests.post(f'http://localhost:8001/api/v1/drawings/{drawing_id}/analyze')
            print(f"AI分析响应状态: {analyze_response.status_code}")
            print(f"AI分析响应: {analyze_response.text}")
            
            if analyze_response.status_code == 200:
                print("✅ AI分析启动成功！")
            else:
                print(f"❌ AI分析启动失败: {analyze_response.text}")
                
        except Exception as e:
            print(f"AI分析测试失败: {str(e)}")
    else:
        print("❌ 跳过AI分析测试，因为上传失败")