from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from langchain.chat_models import init_chat_model
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import PydanticOutputParser, JsonOutputParser
from langchain_core.runnables import RunnableSequence
from langchain.schema import SystemMessage, HumanMessage
from langgraph.graph import StateGraph, END
from langgraph.prebuilt import ToolNode
import json
import base64
from io import BytesIO
from PIL import Image
import logging

logger = logging.getLogger(__name__)

class CharacterInfo(BaseModel):
    name: str
    description: str
    personality: str
    appearance: List[str]
    emotions: List[str]

class SceneInfo(BaseModel):
    setting: str
    time_of_day: str
    mood: str
    key_elements: List[str]
    background_description: str

class DrawingAnalysis(BaseModel):
    characters: List[CharacterInfo]
    scene: SceneInfo
    story_potential: str
    suggested_themes: List[str]
    age_appropriateness: str

class StoryState(BaseModel):
    characters: List[CharacterInfo]
    scene: SceneInfo
    story_outline: str
    current_scene: int
    total_scenes: int
    narration: str
    dialogue: List[str]
    visual_description: str

class AIAnalysisService:
    def __init__(self, api_key: str, model_name: str = "gpt-4.1", base_url: str = "https://yaiapix.ymxmht.cn/v1"):
        self.llm = init_chat_model(
            model_name,
            model_provider="openai",
            api_key=api_key,
            base_url=base_url,
            temperature=0.7,
            max_tokens=2000
        )
        
    def encode_image(self, image_data: bytes) -> str:
        """Convert image bytes to base64 string"""
        return base64.b64encode(image_data).decode('utf-8')
    
    def analyze_drawing(self, image_data: bytes, child_age: int) -> DrawingAnalysis:
        """Analyze children's drawing to extract characters and scenes"""
        try:
            # Convert image to base64
            base64_image = self.encode_image(image_data)
            
            # 创建分析提示词 - 使用更简单的格式
            system_message = """You are an expert at analyzing children's drawings and creating engaging stories from them.
Focus on identifying characters, scenes, and story elements that would appeal to children.
Consider the child's age when analyzing the drawing and suggesting story themes.

IMPORTANT: You MUST respond with a valid JSON object."""

            human_message = [
                {"type": "text", "text": f"Analyze this drawing from a {child_age}-year-old child. Identify characters, scenes, and story potential. Return your analysis as a JSON object with the following structure: characters (array of objects with name, description, personality, appearance array, emotions array), scene (object with setting, time_of_day, mood, key_elements array, background_description), story_potential (string), suggested_themes (array), age_appropriateness (string)."},
                {"type": "image_url", "image_url": {"url": f"data:image/jpeg;base64,{base64_image}"}}
            ]
            
            # 创建消息列表
            messages = [
                SystemMessage(content=system_message),
                HumanMessage(content=human_message)
            ]
            
            # 直接调用模型
            response = self.llm.invoke(messages)
            
            # 尝试解析JSON响应
            try:
                # 首先尝试直接解析为JSON
                import json
                json_data = json.loads(response.content)
                
                # 手动创建DrawingAnalysis对象
                characters = []
                for char_data in json_data.get("characters", []):
                    char = CharacterInfo(
                        name=char_data.get("name", "Unknown"),
                        description=char_data.get("description", ""),
                        personality=char_data.get("personality", ""),
                        appearance=char_data.get("appearance", []),
                        emotions=char_data.get("emotions", [])
                    )
                    characters.append(char)
                
                scene_data = json_data.get("scene", {})
                scene = SceneInfo(
                    setting=scene_data.get("setting", ""),
                    time_of_day=scene_data.get("time_of_day", ""),
                    mood=scene_data.get("mood", ""),
                    key_elements=scene_data.get("key_elements", []),
                    background_description=scene_data.get("background_description", "")
                )
                
                analysis = DrawingAnalysis(
                    characters=characters,
                    scene=scene,
                    story_potential=json_data.get("story_potential", ""),
                    suggested_themes=json_data.get("suggested_themes", []),
                    age_appropriateness=json_data.get("age_appropriateness", "")
                )
                
                logger.info(f"Successfully analyzed drawing for {child_age}-year-old child")
                return analysis
                
            except json.JSONDecodeError as json_error:
                logger.error(f"JSON parsing failed: {str(json_error)}")
                logger.error(f"Raw response: {response.content}")
                
                # 如果JSON解析失败，尝试从文本中提取信息
                return self._create_default_analysis(child_age)
                
        except Exception as e:
            logger.error(f"Error analyzing drawing: {str(e)}")
            return self._create_default_analysis(child_age)
    
    def _create_default_analysis(self, child_age: int) -> DrawingAnalysis:
        """创建默认的分析结果，当AI分析失败时使用"""
        logger.info("Using default analysis due to AI parsing failure")
        
        # 创建默认角色
        default_character = CharacterInfo(
            name="小画家",
            description="一个充满想象力的孩子",
            personality="好奇、有创造力",
            appearance=["可爱的", "充满活力的"],
            emotions=["快乐", "兴奋", "好奇"]
        )
        
        # 创建默认场景
        default_scene = SceneInfo(
            setting="一个神奇的世界",
            time_of_day="白天",
            mood="快乐、充满想象力",
            key_elements=["色彩", "形状", "想象力"],
            background_description="一个充满色彩和想象力的世界，适合儿童的故事创作"
        )
        
        return DrawingAnalysis(
            characters=[default_character],
            scene=default_scene,
            story_potential="这幅画展现了孩子的想象力和创造力，可以发展出关于探索、发现和成长的故事",
            suggested_themes=["想象力", "创造力", "探索", "成长"],
            age_appropriateness=f"适合{child_age}岁儿童的简单故事"
        )

class StoryGenerationService:
    def __init__(self, api_key: str, model_name: str = "gpt-4.1", base_url: str = "https://yaiapix.ymxmht.cn/v1"):
        self.llm = init_chat_model(
            model_name,
            model_provider="openai",
            api_key=api_key,
            base_url=base_url,
            temperature=0.8,
            max_tokens=2000
        )
        self.analysis_service = AIAnalysisService(api_key, model_name, base_url)
        
    def create_story_graph(self) -> StateGraph:
        """Create a LangGraph workflow for story generation"""
        
        # Define the state
        class StoryGenerationState(BaseModel):
            characters: List[CharacterInfo] = []
            scene: Optional[SceneInfo] = None
            story_outline: str = ""
            current_scene: int = 0
            total_scenes: int = 4  # Default 4 scenes for children's stories
            scenes: List[dict] = []
            narration: str = ""
            child_age: int = 5
            
        # Create the graph
        workflow = StateGraph(StoryGenerationState)
        
        # Define nodes
        def generate_outline(state: StoryGenerationState) -> dict:
            """Generate story outline based on characters and scene"""
            outline_prompt = ChatPromptTemplate.from_template("""
            Create a fun, age-appropriate story outline for a {age}-year-old child.
            
            Characters: {characters}
            Scene: {scene}
            
            Create a {total_scenes}-scene story outline with:
            - Clear beginning, middle, and end
            - Simple, engaging plot
            - Age-appropriate themes
            - Opportunities for visual descriptions
            
            Return a structured outline with scene descriptions.
            """)
            
            chain = outline_prompt | self.llm | JsonOutputParser()
            
            result = chain.invoke({
                "age": state.child_age,
                "characters": json.dumps([c.dict() for c in state.characters]),
                "scene": json.dumps(state.scene.dict() if state.scene else {}),
                "total_scenes": state.total_scenes
            })
            
            return {"story_outline": json.dumps(result)}
        
        def generate_scene(state: StoryGenerationState) -> dict:
            """Generate individual scene content"""
            scene_prompt = ChatPromptTemplate.from_template("""
            Write scene {scene_num} of {total_scenes} for a children's story.
            
            Story outline: {outline}
            Characters: {characters}
            Scene setting: {scene}
            Child's age: {age}
            
            Create engaging content with:
            - Simple, clear language suitable for {age}-year-old
            - Vivid visual descriptions for animation
            - Natural dialogue if applicable
            - Gentle conflict and resolution
            - Positive themes and messages
            
            Return structured content with narration, dialogue, and visual description.
            """)
            
            chain = scene_prompt | self.llm | JsonOutputParser()
            
            result = chain.invoke({
                "scene_num": state.current_scene + 1,
                "total_scenes": state.total_scenes,
                "outline": state.story_outline,
                "characters": json.dumps([c.dict() for c in state.characters]),
                "scene": json.dumps(state.scene.dict() if state.scene else {}),
                "age": state.child_age
            })
            
            # Add scene to scenes list
            scenes = state.scenes.copy()
            scenes.append(result)
            
            return {
                "scenes": scenes,
                "current_scene": state.current_scene + 1
            }
        
        def should_continue(state: StoryGenerationState) -> str:
            """Determine if we should generate another scene"""
            if state.current_scene < state.total_scenes:
                return "generate_scene"
            else:
                return "end"
        
        # Add nodes
        workflow.add_node("generate_outline", generate_outline)
        workflow.add_node("generate_scene", generate_scene)
        
        # Add edges
        workflow.add_edge("generate_outline", "generate_scene")
        workflow.add_conditional_edges(
            "generate_scene",
            should_continue,
            {
                "generate_scene": "generate_scene",
                "end": END
            }
        )
        
        # Set entry point
        workflow.set_entry_point("generate_outline")
        
        return workflow.compile()
    
    def generate_story(self, drawing_analysis: DrawingAnalysis, child_age: int) -> dict:
        """Generate a complete children's story from drawing analysis"""
        try:
            # Create initial state
            initial_state = {
                "characters": drawing_analysis.characters,
                "scene": drawing_analysis.scene,
                "child_age": child_age,
                "total_scenes": 4  # 4 scenes for children's stories
            }
            
            # Get the compiled graph
            graph = self.create_story_graph()
            
            # Run the story generation
            result = graph.invoke(initial_state)
            
            logger.info(f"Successfully generated story with {len(result['scenes'])} scenes")
            
            return {
                "scenes": result['scenes'],
                "characters": [c.dict() for c in drawing_analysis.characters],
                "scene": drawing_analysis.scene.dict(),
                "story_potential": drawing_analysis.story_potential,
                "themes": drawing_analysis.suggested_themes
            }
            
        except Exception as e:
            logger.error(f"Error generating story: {str(e)}")
            raise Exception(f"Failed to generate story: {str(e)}")