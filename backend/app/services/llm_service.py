"""
大模型服务模块
封装LangChain调用，支持多种大模型提供商
"""

import logging
from typing import Optional, Dict, Any, List
from langchain.chat_models import init_chat_model
from langchain.schema import BaseMessage, HumanMessage, SystemMessage
from langchain.callbacks.streaming_stdout import StreamingStdOutCallbackHandler

from app.core.config import settings

logger = logging.getLogger(__name__)


class LLMService:
    """大模型服务类"""
    
    def __init__(self):
        self.model = None
        self._initialize_model()
    
    def _initialize_model(self):
        """初始化大模型"""
        try:
            # 使用配置中的参数初始化模型
            self.model = init_chat_model(
                settings.LLM_MODEL_NAME,
                model_provider=settings.LLM_PROVIDER,
                temperature=settings.LLM_TEMPERATURE,
                api_key=settings.LLM_API_KEY,
                base_url=settings.LLM_BASE_URL,
                max_tokens=settings.LLM_MAX_TOKENS,
            )
            logger.info(f"大模型初始化成功: {settings.LLM_PROVIDER} - {settings.LLM_MODEL_NAME}")
        except Exception as e:
            logger.error(f"大模型初始化失败: {str(e)}")
            raise
    
    async def generate_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> str:
        """
        生成文本响应
        
        Args:
            prompt: 用户提示词
            system_message: 系统消息（可选）
            temperature: 温度参数（可选，覆盖默认设置）
            max_tokens: 最大令牌数（可选，覆盖默认设置）
            **kwargs: 其他参数
            
        Returns:
            生成的文本响应
        """
        try:
            messages = []
            
            # 添加系统消息
            if system_message:
                messages.append(SystemMessage(content=system_message))
            
            # 添加用户消息
            messages.append(HumanMessage(content=prompt))
            
            # 调用模型生成响应
            response = await self.model.ainvoke(
                messages,
                temperature=temperature or settings.LLM_TEMPERATURE,
                max_tokens=max_tokens or settings.LLM_MAX_TOKENS,
                **kwargs
            )
            
            return response.content
            
        except Exception as e:
            logger.error(f"生成响应失败: {str(e)}")
            raise
    
    async def generate_stream_response(
        self,
        prompt: str,
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ):
        """
        生成流式文本响应
        
        Args:
            prompt: 用户提示词
            system_message: 系统消息（可选）
            temperature: 温度参数（可选，覆盖默认设置）
            max_tokens: 最大令牌数（可选，覆盖默认设置）
            **kwargs: 其他参数
            
        Yields:
            生成的文本片段
        """
        try:
            messages = []
            
            # 添加系统消息
            if system_message:
                messages.append(SystemMessage(content=system_message))
            
            # 添加用户消息
            messages.append(HumanMessage(content=prompt))
            
            # 流式调用模型
            async for chunk in self.model.astream(
                messages,
                temperature=temperature or settings.LLM_TEMPERATURE,
                max_tokens=max_tokens or settings.LLM_MAX_TOKENS,
                **kwargs
            ):
                if chunk.content:
                    yield chunk.content
                    
        except Exception as e:
            logger.error(f"生成流式响应失败: {str(e)}")
            raise
    
    async def batch_generate(
        self,
        prompts: List[str],
        system_message: Optional[str] = None,
        temperature: Optional[float] = None,
        max_tokens: Optional[int] = None,
        **kwargs
    ) -> List[str]:
        """
        批量生成文本响应
        
        Args:
            prompts: 用户提示词列表
            system_message: 系统消息（可选）
            temperature: 温度参数（可选，覆盖默认设置）
            max_tokens: 最大令牌数（可选，覆盖默认设置）
            **kwargs: 其他参数
            
        Returns:
            生成的文本响应列表
        """
        try:
            results = []
            for prompt in prompts:
                response = await self.generate_response(
                    prompt=prompt,
                    system_message=system_message,
                    temperature=temperature,
                    max_tokens=max_tokens,
                    **kwargs
                )
                results.append(response)
            
            return results
            
        except Exception as e:
            logger.error(f"批量生成响应失败: {str(e)}")
            raise
    
    def get_model_info(self) -> Dict[str, Any]:
        """获取模型信息"""
        return {
            "provider": settings.LLM_PROVIDER,
            "model_name": settings.LLM_MODEL_NAME,
            "base_url": settings.LLM_BASE_URL,
            "temperature": settings.LLM_TEMPERATURE,
            "max_tokens": settings.LLM_MAX_TOKENS
        }


# 全局LLM服务实例
llm_service = LLMService()