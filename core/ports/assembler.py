from abc import ABC, abstractmethod

class VideoAssemblerPort(ABC):
    @abstractmethod
    def merge_video_audio(self, video_path: str, audio_path: str, output_path: str) -> str:
        """
        Merge video and audio tracks, loop or stretch video if necessary to match audio length, and save to output_path.
        Returns the path of the merged output file.
        """
        pass
