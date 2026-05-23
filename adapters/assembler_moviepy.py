import os
from pathlib import Path
from moviepy import VideoFileClip, AudioFileClip
from moviepy.video.fx import Loop
from core.ports.assembler import VideoAssemblerPort

class MoviePyAssemblerAdapter(VideoAssemblerPort):
    def merge_video_audio(self, video_path: str, audio_path: str, output_path: str) -> str:
        # Ensure output directory exists
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        if not os.path.exists(video_path):
            raise FileNotFoundError(f"Source video file not found: {video_path}")
        if not os.path.exists(audio_path):
            raise FileNotFoundError(f"Source audio file not found: {audio_path}")

        print(f"[*] Loading video: {video_path}")
        print(f"[*] Loading audio: {audio_path}")

        video_clip = VideoFileClip(video_path)
        audio_clip = AudioFileClip(audio_path)

        video_dur = video_clip.duration
        audio_dur = audio_clip.duration

        print(f"[*] Video duration: {video_dur:.2f}s | Audio duration: {audio_dur:.2f}s")

        if video_dur < audio_dur:
            print(f"[*] Looping video to match audio length ({audio_dur:.2f}s)...")
            video_clip = video_clip.with_effects([Loop(duration=audio_dur)])
        else:
            print(f"[*] Trimming video to match audio length ({audio_dur:.2f}s)...")
            video_clip = video_clip.subclip(0, audio_dur)

        # Set audio
        final_clip = video_clip.with_audio(audio_clip)

        # Temporary audio file path for Windows compatibility (avoiding lock issues)
        temp_audio_path = str(Path(output_path).parent / f"temp_audio_{os.path.basename(output_path)}.m4a")

        print(f"[*] Writing final assembled video to: {output_path}")
        try:
            final_clip.write_videofile(
                output_path,
                codec='libx264',
                audio_codec='aac',
                temp_audiofile=temp_audio_path,
                remove_temp=True,
                fps=24,
                logger=None # Suppress verbose progress bars to clean CLI logs
            )
        finally:
            # Explicitly close clips to release Windows file locks
            video_clip.close()
            audio_clip.close()
            final_clip.close()

        print("[+] Assembly complete.")
        return output_path
