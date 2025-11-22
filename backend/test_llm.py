"""
大模型服务测试脚本
"""

import asyncio
import logging
import sys
from pathlib import Path

# 添加项目根目录到Python路径
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from app.services.llm_service import llm_service

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)


async def test_basic_generation():
    """测试基本文本生成"""
    print("=== 测试基本文本生成 ===")
    try:
        response = await llm_service.generate_response(
            prompt="请用中文回答：什么是人工智能？",
            system_message="你是一个专业的AI助手，请用简洁明了的语言回答问题。"
        )
        print(f"回答: {response}")
        print("✓ 基本文本生成测试通过\n")
        return True
    except Exception as e:
        print(f"✗ 基本文本生成测试失败: {str(e)}\n")
        return False


async def test_stream_generation():
    """测试流式文本生成"""
    print("=== 测试流式文本生成 ===")
    try:
        print("流式输出开始:")
        full_response = ""
        async for chunk in llm_service.generate_stream_response(
            prompt="请用中文写一首关于春天的短诗",
            system_message="你是一个诗人，请创作优美的诗歌。"
        ):
            print(chunk, end="", flush=True)
            full_response += chunk
        
        print("\n✓ 流式文本生成测试通过\n")
        return True
    except Exception as e:
        print(f"\n✗ 流式文本生成测试失败: {str(e)}\n")
        return False


async def test_batch_generation():
    """测试批量文本生成"""
    print("=== 测试批量文本生成 ===")
    try:
        prompts = [
            "请用中文回答：什么是机器学习？",
            "请用中文回答：什么是深度学习？",
            "请用中文回答：什么是神经网络？"
        ]
        
        responses = await llm_service.batch_generate(
            prompts=prompts,
            system_message="你是一个专业的AI助手，请用简洁明了的语言回答问题。"
        )
        
        for i, (prompt, response) in enumerate(zip(prompts, responses)):
            print(f"问题 {i+1}: {prompt}")
            print(f"回答 {i+1}: {response}")
            print("-" * 50)
        
        print("✓ 批量文本生成测试通过\n")
        return True
    except Exception as e:
        print(f"✗ 批量文本生成测试失败: {str(e)}\n")
        return False


async def test_model_info():
    """测试模型信息获取"""
    print("=== 测试模型信息获取 ===")
    try:
        model_info = llm_service.get_model_info()
        print("模型配置信息:")
        for key, value in model_info.items():
            print(f"  {key}: {value}")
        print("✓ 模型信息获取测试通过\n")
        return True
    except Exception as e:
        print(f"✗ 模型信息获取测试失败: {str(e)}\n")
        return False


async def test_custom_parameters():
    """测试自定义参数"""
    print("=== 测试自定义参数 ===")
    try:
        response = await llm_service.generate_response(
            prompt="请用中文写一个关于夏天的句子",
            temperature=0.8,  # 更高的创造性
            max_tokens=100,   # 限制输出长度
            system_message="你是一个创意写作助手。"
        )
        print(f"自定义参数输出: {response}")
        print("✓ 自定义参数测试通过\n")
        return True
    except Exception as e:
        print(f"✗ 自定义参数测试失败: {str(e)}\n")
        return False


async def run_all_tests():
    """运行所有测试"""
    print("开始大模型服务测试...\n")
    
    tests = [
        test_model_info,
        test_basic_generation,
        test_custom_parameters,
        test_stream_generation,
        test_batch_generation
    ]
    
    passed = 0
    total = len(tests)
    
    for test in tests:
        if await test():
            passed += 1
    
    print(f"\n=== 测试结果汇总 ===")
    print(f"通过测试: {passed}/{total}")
    print(f"成功率: {passed/total*100:.1f}%")
    
    if passed == total:
        print("🎉 所有测试通过！")
    else:
        print("⚠️  部分测试失败，请检查配置和API密钥")


if __name__ == "__main__":
    asyncio.run(run_all_tests())