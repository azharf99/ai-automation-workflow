import asyncio
from typing import Optional
from pathlib import Path
import edge_tts
from elevenlabs import ElevenLabs
from core.ports.tts import TTSPort

class EdgeTTSAdapter(TTSPort):
    def __init__(self, default_voice: str = "id-ID-ArdiNeural"):
        self.default_voice = default_voice

    def generate_audio(self, text: str, output_path: str, voice_name: Optional[str] = None) -> str:
        voice = voice_name or self.default_voice
        # Ensure parent directories exist
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)
        
        async def _generate():
            communicate = edge_tts.Communicate(text, voice)
            await communicate.save(output_path)

        asyncio.run(_generate())
        return output_path


class ElevenLabsTTSAdapter(TTSPort):
    def __init__(self, api_key: str, default_voice: str = "Rachel"):
        self.client = ElevenLabs(api_key=api_key)
        self.default_voice = default_voice

    def generate_audio(self, text: str, output_path: str, voice_name: Optional[str] = None) -> str:
        voice = voice_name or self.default_voice
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        audio_generator = self.client.generate(
            text=text,
            voice=voice,
            model="eleven_multilingual_v2"
        )
        
        # Save generator to file
        with open(output_path, "wb") as f:
            for chunk in audio_generator:
                if chunk:
                    f.write(chunk)

        return output_path
