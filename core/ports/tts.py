from abc import ABC, abstractmethod
from typing import Optional

class TTSPort(ABC):
    @abstractmethod
    def generate_audio(self, text: str, output_path: str, voice_name: Optional[str] = None) -> str:
        """
        Convert text to speech and save to output_path. Returns the path of the generated audio file.
        """
        pass
