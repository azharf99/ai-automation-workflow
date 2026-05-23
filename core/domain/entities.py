from pydantic import BaseModel, Field
from typing import Optional

class VideoConcept(BaseModel):
    theme: str = Field(..., description="The main theme of the video (e.g. coding anxiety, math is fun)")
    angle: str = Field(..., description="The hook or angle of the video targeting parents or kids")
    visual_description: str = Field(..., description="General visual theme and vibe of the video")
    target_audience: str = Field(..., description="Audience targeting (e.g., 'Parents of 7-10 y/o', 'Teenagers 13-17')")

class VideoScript(BaseModel):
    concept: VideoConcept
    voiceover_text: str = Field(..., description="The exact spoken script in Indonesian language")
    visual_prompt: str = Field(..., description="Highly detailed prompt in English for the Higgsfield text-to-video model, maintaining avatar details")
    caption_text: Optional[str] = Field(None, description="Short, punchy on-screen caption text or hook")

class GeneratedAssets(BaseModel):
    concept: VideoConcept
    script: VideoScript
    audio_path: Optional[str] = None
    video_path: Optional[str] = None
    output_path: Optional[str] = None
