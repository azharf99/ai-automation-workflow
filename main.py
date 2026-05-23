import argparse
import sys
import os
from pathlib import Path
from infrastructure.config import AppConfig
from adapters.llm_adapters import GroqLLMAdapter, GeminiLLMAdapter
from adapters.tts_adapters import EdgeTTSAdapter, ElevenLabsTTSAdapter, GeminiTTSAdapter
from adapters.video_higgsfield import HiggsfieldVideoGenAdapter
from adapters.assembler_moviepy import MoviePyAssemblerAdapter
from core.use_cases.generate_video import GenerateVideoUseCase

def main():
    parser = argparse.ArgumentParser(
        description="Algonova Indonesia - AI Video Automation Pipeline (Clean Architecture)"
    )
    parser.add_argument("--theme", type=str, required=True, help="Theme for the video (e.g. coding anxiety, math tricks)")
    parser.add_argument("--audience", type=str, default="Parents and kids 5-17 years old in Indonesia", help="Target audience details")
    parser.add_argument("--bulk", action="store_true", help="Generate multiple videos in bulk")
    parser.add_argument("--count", type=int, default=3, help="Number of videos to generate (only for bulk mode)")
    parser.add_argument("--dry-run", dest="dry_run", action="store_true", help="Run without consuming LLM/ElevenLabs/Higgsfield real APIs/tokens")
    parser.set_defaults(dry_run=None) # default to AppConfig.DRY_RUN if not explicitly overridden

    args = parser.parse_args()

    # Load and override configs if arguments are set
    if args.dry_run is not None:
        AppConfig.DRY_RUN = args.dry_run

    print("=============================================================")
    print("      Algonova Indonesia AI Video Automation Pipeline        ")
    print("=============================================================")
    print(f"[*] Dry-Run Mode: {AppConfig.DRY_RUN}")
    print(f"[*] LLM Provider: {AppConfig.LLM_PROVIDER.upper()} (Model: {AppConfig.LLM_MODEL})")
    if AppConfig.HIGGSFIELD_ALL_IN_ONE:
        print(f"[*] Pipeline Mode: Higgsfield All-in-One (Model: {AppConfig.HIGGSFIELD_MODEL})")
        print(f"[*] TTS Provider: None (Handled by Higgsfield)")
    else:
        print(f"[*] Pipeline Mode: Mixed (TTS + Video Assembly)")
        print(f"[*] TTS Provider: {AppConfig.TTS_PROVIDER.upper()} (Voice: {AppConfig.TTS_VOICE})")
    print(f"[*] Output Directory: {AppConfig.OUTPUT_DIR}")
    print("=============================================================\n")

    # Validate configurations
    try:
        AppConfig.validate()
    except ValueError as e:
        print(f"[-] Configuration Error: {e}")
        print("Please check your .env file or environment variables.")
        sys.exit(1)

    # 1. Instantiate Adapters
    # LLM Adapter
    if AppConfig.LLM_PROVIDER == "groq":
        # If dry-run and no key is provided, we can use a Mock LLM or try to run, but Pydantic schemas are better with mock values.
        # Let's provide a mock fallback if Groq Key is missing and dry-run is True.
        if AppConfig.DRY_RUN and not AppConfig.GROQ_API_KEY:
            print("[*] Dry-run enabled and no Groq key found. Using Mock LLM.")
            from unittest.mock import MagicMock
            from core.domain.entities import VideoConcept, VideoScript
            llm_adapter = MagicMock()
            llm_adapter.generate_concept.return_value = VideoConcept(
                theme=args.theme,
                angle="Why coding is crucial for children in the modern era.",
                visual_description="A virtual teacher showcasing neat graphics on a digital board.",
                target_audience=args.audience
            )
            llm_adapter.generate_concepts_bulk.return_value = [
                VideoConcept(
                    theme=args.theme,
                    angle=f"Angle {i}: Resolving anxiety with code.",
                    visual_description="A teacher speaking to the camera.",
                    target_audience=args.audience
                ) for i in range(args.count)
            ]
            llm_adapter.generate_script.return_value = VideoScript(
                concept=llm_adapter.generate_concept.return_value,
                voiceover_text="Belajar koding sekarang seru banget di Algonova! Jangan sampai anak Anda tertinggal di era digital.",
                visual_prompt="3D animation, friendly teacher character explaining coding on a digital blackboard.",
                caption_text="Yuk Belajar Koding!"
            )
        else:
            llm_adapter = GroqLLMAdapter(api_key=AppConfig.GROQ_API_KEY, model_name=AppConfig.LLM_MODEL)
    elif AppConfig.LLM_PROVIDER == "gemini":
        if AppConfig.DRY_RUN and not AppConfig.GEMINI_API_KEY:
            print("[*] Dry-run enabled and no Gemini key found. Using Mock LLM.")
            # similar fallback mock
            from unittest.mock import MagicMock
            from core.domain.entities import VideoConcept, VideoScript
            llm_adapter = MagicMock()
            llm_adapter.generate_concept.return_value = VideoConcept(
                theme=args.theme,
                angle="Interactive math vs boring equations.",
                visual_description="Teacher drawing fun geometry.",
                target_audience=args.audience
            )
            llm_adapter.generate_concepts_bulk.return_value = [
                VideoConcept(
                    theme=args.theme,
                    angle=f"Math trick {i} that school didn't teach.",
                    visual_description="Teacher in class showing math animation.",
                    target_audience=args.audience
                ) for i in range(args.count)
            ]
            llm_adapter.generate_script.return_value = VideoScript(
                concept=llm_adapter.generate_concept.return_value,
                voiceover_text="Bikin matematika jadi seru dan gampang dipahami di Algonova!",
                visual_prompt="3D animated teacher character smiling, numbers and math formulas floating around, bright colors.",
                caption_text="Math is Fun!"
            )
        else:
            llm_adapter = GeminiLLMAdapter(api_key=AppConfig.GEMINI_API_KEY, model_name=AppConfig.LLM_MODEL)
    else:
        print(f"[-] Unsupported LLM Provider: {AppConfig.LLM_PROVIDER}")
        sys.exit(1)

    # TTS Adapter
    if AppConfig.TTS_PROVIDER == "edge":
        tts_adapter = EdgeTTSAdapter(default_voice=AppConfig.TTS_VOICE)
    elif AppConfig.TTS_PROVIDER == "elevenlabs":
        if AppConfig.DRY_RUN and not AppConfig.ELEVENLABS_API_KEY:
            print("[*] Dry-run enabled and no ElevenLabs key. Falling back to EdgeTTS for voiceover.")
            tts_adapter = EdgeTTSAdapter(default_voice="id-ID-ArdiNeural")
        else:
            tts_adapter = ElevenLabsTTSAdapter(api_key=AppConfig.ELEVENLABS_API_KEY, default_voice=AppConfig.TTS_VOICE)
    elif AppConfig.TTS_PROVIDER == "gemini":
        if AppConfig.DRY_RUN and not AppConfig.GEMINI_API_KEY:
            print("[*] Dry-run enabled and no Gemini key. Falling back to EdgeTTS for voiceover.")
            tts_adapter = EdgeTTSAdapter(default_voice="id-ID-ArdiNeural")
        else:
            # Check if voice name is supported in prebuilt voices, otherwise fallback to "Puck"
            gemini_voice = AppConfig.TTS_VOICE if AppConfig.TTS_VOICE in ["Aoede", "Puck", "Charon", "Kore", "Fenrir"] else "Puck"
            # We default to gemini-3.1-flash-tts-preview for high-quality TTS
            tts_adapter = GeminiTTSAdapter(
                api_key=AppConfig.GEMINI_API_KEY, 
                default_voice=gemini_voice, 
                model_name="gemini-3.1-flash-tts-preview"
            )
    else:
        print(f"[-] Unsupported TTS Provider: {AppConfig.TTS_PROVIDER}")
        sys.exit(1)

    # Video Gen Adapter
    video_gen_adapter = HiggsfieldVideoGenAdapter(
        cli_path=AppConfig.HIGGSFIELD_CLI_PATH,
        dry_run=AppConfig.DRY_RUN,
        dummy_video_path=AppConfig.DUMMY_VIDEO_PATH,
        model_name=AppConfig.HIGGSFIELD_MODEL
    )

    # Video Assembler Adapter (MoviePy uses local FFmpeg via imageio-ffmpeg automatically)
    assembler_adapter = MoviePyAssemblerAdapter()

    # 2. Instantiate Use Case
    pipeline = GenerateVideoUseCase(
        llm_port=llm_adapter,
        tts_port=tts_adapter,
        video_gen_port=video_gen_adapter,
        assembler_port=assembler_adapter,
        avatar_description=AppConfig.AVATAR_DESCRIPTION,
        avatar_image_path=AppConfig.AVATAR_IMAGE_PATH,
        all_in_one=AppConfig.HIGGSFIELD_ALL_IN_ONE
    )

    # 3. Run Pipeline
    try:
        if args.bulk:
            print(f"[*] Launching BULK execution (generating {args.count} videos)...")
            results = pipeline.execute_bulk(
                theme=args.theme,
                target_audience=args.audience,
                output_dir=AppConfig.OUTPUT_DIR,
                count=args.count,
                voice_name=AppConfig.TTS_VOICE
            )
            print(f"\n[+] Bulk generation finished. Generated {len(results)} videos in '{AppConfig.OUTPUT_DIR}'.")
        else:
            print("[*] Launching SINGLE video execution...")
            result = pipeline.execute(
                theme=args.theme,
                target_audience=args.audience,
                output_dir=AppConfig.OUTPUT_DIR,
                voice_name=AppConfig.TTS_VOICE
            )
            print(f"\n[+] Video successfully created: {result.output_path}")

    except Exception as e:
        print(f"\n[-] Execution failed: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)

if __name__ == "__main__":
    main()
