import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

class AppConfig:
    # API Keys
    GROQ_API_KEY = os.getenv("GROQ_API_KEY", "")
    GEMINI_API_KEY = os.getenv("GEMINI_API_KEY", "")
    ELEVENLABS_API_KEY = os.getenv("ELEVENLABS_API_KEY", "")

    # Providers Selection
    LLM_PROVIDER = os.getenv("LLM_PROVIDER", "groq").lower()  # 'groq' or 'gemini'
    TTS_PROVIDER = os.getenv("TTS_PROVIDER", "edge").lower()    # 'edge', 'elevenlabs', or 'gemini'
    
    # Model/Voice details
    LLM_MODEL = os.getenv("LLM_MODEL", "llama-3.3-70b-versatile")
    TTS_VOICE = os.getenv("TTS_VOICE", "id-ID-ArdiNeural") # default edge-tts Indonesian voice

    # Higgsfield config
    HIGGSFIELD_CLI_PATH = os.getenv("HIGGSFIELD_CLI_PATH", "higgsfield")
    DRY_RUN = os.getenv("DRY_RUN", "False").lower() in ("true", "1", "yes")
    DUMMY_VIDEO_PATH = os.getenv("DUMMY_VIDEO_PATH", "")
    HIGGSFIELD_ALL_IN_ONE = os.getenv("HIGGSFIELD_ALL_IN_ONE", "False").lower() in ("true", "1", "yes")
    HIGGSFIELD_MODEL = os.getenv("HIGGSFIELD_MODEL", "seedance_2_0")

    # Avatar configuration
    AVATAR_DESCRIPTION = os.getenv(
        "AVATAR_DESCRIPTION",
        "A friendly Indonesian male math and coding teacher, 30 years old, wearing glasses and a neat blue polo shirt, smiling warmly, animated 3D style, colorful modern technology school background."
    )
    AVATAR_IMAGE_PATH = os.getenv("AVATAR_IMAGE_PATH", "./avatars")

    # Directories
    OUTPUT_DIR = os.getenv("OUTPUT_DIR", "./outputs")

    @classmethod
    def validate(cls):
        """Validate crucial configuration settings depending on provider selection."""
        if cls.DRY_RUN:
            return  # skip validation in dry-run mode

        if cls.LLM_PROVIDER == "groq" and not cls.GROQ_API_KEY:
            raise ValueError("LLM_PROVIDER is set to 'groq' but GROQ_API_KEY is empty.")
        if cls.LLM_PROVIDER == "gemini" and not cls.GEMINI_API_KEY:
            raise ValueError("LLM_PROVIDER is set to 'gemini' but GEMINI_API_KEY is empty.")
        
        # Only validate TTS key if Higgsfield All-in-One is NOT enabled
        if not cls.HIGGSFIELD_ALL_IN_ONE:
            if cls.TTS_PROVIDER == "elevenlabs" and not cls.ELEVENLABS_API_KEY:
                raise ValueError("TTS_PROVIDER is set to 'elevenlabs' but ELEVENLABS_API_KEY is empty.")
            if cls.TTS_PROVIDER == "gemini" and not cls.GEMINI_API_KEY:
                raise ValueError("TTS_PROVIDER is set to 'gemini' but GEMINI_API_KEY is empty.")

        if cls.HIGGSFIELD_ALL_IN_ONE:
            if not cls.AVATAR_IMAGE_PATH:
                raise ValueError("HIGGSFIELD_ALL_IN_ONE is True but AVATAR_IMAGE_PATH is empty.")
            if not os.path.exists(cls.AVATAR_IMAGE_PATH):
                raise ValueError(
                    f"HIGGSFIELD_ALL_IN_ONE is True, which requires a valid AVATAR_IMAGE_PATH. "
                    f"Path '{cls.AVATAR_IMAGE_PATH}' does not exist."
                )
