from abc import ABC, abstractmethod
from typing import Optional

class VideoGenPort(ABC):
    @abstractmethod
    def generate_video(self, prompt: str, output_path: str, avatar_image_path: Optional[str] = None) -> str:
        """
        Generate video from prompt, using avatar image as reference if provided, and save to output_path.
        Returns the path of the generated video file.
        """
        pass
