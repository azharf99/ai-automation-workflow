import asyncio
from typing import Optional
from pathlib import Path
import edge_tts
from elevenlabs import ElevenLabs
from google import genai
from google.genai import types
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


class GeminiTTSAdapter(TTSPort):
    def __init__(self, api_key: str, default_voice: str = "Puck", model_name: str = "gemini-3.1-flash-tts-preview"):
        self.client = genai.Client(api_key=api_key)
        self.default_voice = default_voice
        self.model_name = model_name

    def generate_audio(self, text: str, output_path: str, voice_name: Optional[str] = None) -> str:
        voice = voice_name or self.default_voice
        
        # Change suffix to .wav since Gemini returns WAV container bytes
        out_p = Path(output_path)
        if out_p.suffix.lower() == ".mp3":
            output_path = str(out_p.with_suffix(".wav"))
            
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        # Configure Gemini content generation for audio output
        config = types.GenerateContentConfig(
            response_modalities=["audio"],
            speech_config=types.SpeechConfig(
                voice_config=types.VoiceConfig(
                    prebuilt_voice_config=types.PrebuiltVoiceConfig(
                        voice_name=voice
                    )
                )
            )
        )

        # Prompt instruction ensuring model recites text exactly
        prompt = f"Please read the following text aloud exactly as written, with no extra conversational preamble, commentary, or postscript. Text to read:\n\n{text}"

        print(f"[*] Calling Gemini TTS ({self.model_name}) using voice '{voice}'...")
        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config=config
        )

        audio_bytes = None
        # Extract audio bytes from candidates
        if response.candidates:
            for candidate in response.candidates:
                if candidate.content and candidate.content.parts:
                    for part in candidate.content.parts:
                        if part.inline_data:
                            audio_bytes = part.inline_data.data
                            break
                    if audio_bytes:
                        break

        # Fallback extraction from first part if structured check fails
        if not audio_bytes:
            try:
                part = response.candidates[0].content.parts[0]
                if part.inline_data:
                    audio_bytes = part.inline_data.data
            except Exception:
                pass

        if not audio_bytes:
            raise RuntimeError("Failed to extract audio bytes from Gemini TTS response.")

        # Wrap raw PCM (audio/l16; rate=24000; channels=1) in a WAV container so FFmpeg can decode it
        import wave
        with wave.open(output_path, "wb") as wav_file:
            wav_file.setnchannels(1)      # mono
            wav_file.setsampwidth(2)      # 16-bit (2 bytes)
            wav_file.setframerate(24000)  # 24kHz sample rate
            wav_file.writeframes(audio_bytes)

        return output_path
