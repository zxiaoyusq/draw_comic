from typing import Dict, List, Optional, Any
from pydantic import BaseModel
from langchain_openai import ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import JsonOutputParser
import json
import logging

logger = logging.getLogger(__name__)

class AnimationFrame(BaseModel):
    frame_number: int
    description: str
    character_positions: List[Dict[str, Any]]
    background_elements: List[str]
    transition: str
    duration: float  # seconds

class AnimationSequence(BaseModel):
    scene_id: int
    frames: List[AnimationFrame]
    total_duration: float
    key_actions: List[str]

class VoiceOverSegment(BaseModel):
    text: str
    timing: float  # when to start speaking
    duration: float  # how long to speak
    emotion: str
    character: Optional[str] = None

class AnimationGenerationService:
    def __init__(self, openai_api_key: str):
        self.llm = ChatOpenAI(
            api_key=openai_api_key,
            model="gpt-4o-mini",
            temperature=0.6
        )
    
    def create_animation_prompt(self, scene_content: dict, characters: List[dict]) -> str:
        """Create detailed animation prompt for AI image generation"""
        
        # Extract key elements from scene
        narration = scene_content.get('narration', '')
        visual_description = scene_content.get('visual_description', '')
        dialogue = scene_content.get('dialogue', [])
        
        # Create character descriptions
        character_descs = []
        for char in characters:
            desc = f"{char['name']}: {char['appearance'][0] if char['appearance'] else 'friendly character'}"
            character_descs.append(desc)
        
        # Build animation prompt
        prompt = f"""
        Create a simple, child-friendly animation scene based on:
        
        Story: {narration}
        Visual: {visual_description}
        Characters: {', '.join(character_descs)}
        
        Style requirements:
        - Bright, colorful cartoon style
        - Simple shapes and movements
        - Age-appropriate for young children
        - Warm and friendly atmosphere
        - Clear, distinct characters
        - Smooth, gentle animations
        
        Focus on key story moments and character expressions.
        Make it engaging but not overwhelming for children.
        """
        
        return prompt.strip()
    
    def generate_animation_frames(self, scene_content: dict, characters: List[dict]) -> List[AnimationFrame]:
        """Generate animation frame descriptions from scene content"""
        try:
            # Create frame generation prompt
            frame_prompt = ChatPromptTemplate.from_template("""
            Break down this children's story scene into simple animation frames.
            
            Scene narration: {narration}
            Visual description: {visual_description}
            Characters: {characters}
            Dialogue: {dialogue}
            
            Create 3-5 simple animation frames that tell the story visually.
            Each frame should:
            - Show clear character positions and expressions
            - Include key background elements
            - Have smooth transitions
            - Be age-appropriate for young children
            - Focus on the main story beat
            
            Return structured frame descriptions with:
            - frame_number
            - description
            - character_positions (list of {character_name, x, y, expression, action})
            - background_elements
            - transition (how to move to next frame)
            - duration (seconds, typically 1-3 seconds per frame)
            """)
            
            chain = frame_prompt | self.llm | JsonOutputParser()
            
            result = chain.invoke({
                "narration": scene_content.get('narration', ''),
                "visual_description": scene_content.get('visual_description', ''),
                "characters": json.dumps(characters),
                "dialogue": json.dumps(scene_content.get('dialogue', []))
            })
            
            # Convert to AnimationFrame objects
            frames = []
            for frame_data in result:
                frame = AnimationFrame(
                    frame_number=frame_data['frame_number'],
                    description=frame_data['description'],
                    character_positions=frame_data['character_positions'],
                    background_elements=frame_data['background_elements'],
                    transition=frame_data['transition'],
                    duration=float(frame_data['duration'])
                )
                frames.append(frame)
            
            logger.info(f"Generated {len(frames)} animation frames")
            return frames
            
        except Exception as e:
            logger.error(f"Error generating animation frames: {str(e)}")
            # Return default frames if generation fails
            return self._create_default_frames(scene_content, characters)
    
    def _create_default_frames(self, scene_content: dict, characters: List[dict]) -> List[AnimationFrame]:
        """Create simple default frames as fallback"""
        return [
            AnimationFrame(
                frame_number=1,
                description="Characters appear in the scene",
                character_positions=[
                    {
                        "character_name": char.get('name', 'Character'),
                        "x": 100 + (i * 150),
                        "y": 200,
                        "expression": "happy",
                        "action": "standing"
                    } for i, char in enumerate(characters[:2])  # Max 2 characters
                ],
                background_elements=["sky", "ground", "simple background"],
                transition="fade in",
                duration=2.0
            ),
            AnimationFrame(
                frame_number=2,
                description="Characters interact in the scene",
                character_positions=[
                    {
                        "character_name": char.get('name', 'Character'),
                        "x": 100 + (i * 100),
                        "y": 200,
                        "expression": "talking",
                        "action": "gesturing"
                    } for i, char in enumerate(characters[:2])
                ],
                background_elements=["sky", "ground", "simple background"],
                transition="smooth movement",
                duration=2.5
            )
        ]
    
    def generate_voice_over_timing(self, scene_content: dict) -> List[VoiceOverSegment]:
        """Generate voice-over timing and segments"""
        try:
            narration = scene_content.get('narration', '')
            dialogue = scene_content.get('dialogue', [])
            
            # Simple timing calculation
            segments = []
            current_time = 0.5  # Start after half second
            
            # Add narration segment
            if narration:
                # Estimate duration (roughly 150 words per minute for children's stories)
                word_count = len(narration.split())
                duration = max(1.0, word_count / 2.5)  # Minimum 1 second
                
                segments.append(VoiceOverSegment(
                    text=narration,
                    timing=current_time,
                    duration=duration,
                    emotion="friendly",
                    character=None
                ))
                current_time += duration + 0.5  # Add pause
            
            # Add dialogue segments
            for line in dialogue:
                if isinstance(line, dict) and 'text' in line:
                    text = line['text']
                    character = line.get('character', 'Unknown')
                else:
                    text = str(line)
                    character = 'Character'
                
                word_count = len(text.split())
                duration = max(0.5, word_count / 3.0)  # Shorter for dialogue
                
                segments.append(VoiceOverSegment(
                    text=text,
                    timing=current_time,
                    duration=duration,
                    emotion="conversational",
                    character=character
                ))
                current_time += duration + 0.3  # Shorter pause between dialogue
            
            logger.info(f"Generated {len(segments)} voice-over segments")
            return segments
            
        except Exception as e:
            logger.error(f"Error generating voice-over timing: {str(e)}")
            return []
    
    def create_animation_sequence(self, scene_content: dict, characters: List[dict]) -> AnimationSequence:
        """Create complete animation sequence for a scene"""
        try:
            # Generate animation frames
            frames = self.generate_animation_frames(scene_content, characters)
            
            # Calculate total duration
            total_duration = sum(frame.duration for frame in frames)
            
            # Extract key actions from scene
            key_actions = []
            if 'narration' in scene_content:
                key_actions.append(f"Narration: {scene_content['narration'][:50]}...")
            for dialogue in scene_content.get('dialogue', []):
                if isinstance(dialogue, dict) and 'text' in dialogue:
                    key_actions.append(f"Dialogue: {dialogue['text'][:30]}...")
            
            sequence = AnimationSequence(
                scene_id=scene_content.get('scene_id', 1),
                frames=frames,
                total_duration=total_duration,
                key_actions=key_actions[:3]  # Keep top 3 actions
            )
            
            logger.info(f"Created animation sequence with {len(frames)} frames")
            return sequence
            
        except Exception as e:
            logger.error(f"Error creating animation sequence: {str(e)}")
            raise Exception(f"Failed to create animation sequence: {str(e)}")