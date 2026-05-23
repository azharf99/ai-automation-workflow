from abc import ABC, abstractmethod
from typing import List
from core.domain.entities import VideoConcept, VideoScript

class LLMPort(ABC):
    @abstractmethod
    def generate_concept(self, theme: str, target_audience: str, avatar_description: str) -> VideoConcept:
        """
        Generate a single video concept based on a theme and target audience.
        """
        pass

    @abstractmethod
    def generate_concepts_bulk(self, theme: str, target_audience: str, avatar_description: str, count: int) -> List[VideoConcept]:
        """
        Generate multiple distinct video concepts based on a general theme and audience.
        """
        pass

    @abstractmethod
    def generate_script(self, concept: VideoConcept, avatar_description: str) -> VideoScript:
        """
        Generate a voiceover script (Indonesian) and visual prompt (English, containing avatar description).
        """
        pass
