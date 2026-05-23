import subprocess
import os
import shutil
from typing import Optional
from pathlib import Path
from core.ports.video_gen import VideoGenPort

class HiggsfieldVideoGenAdapter(VideoGenPort):
    def __init__(self, cli_path: str = "higgsfield", dry_run: bool = False, dummy_video_path: Optional[str] = None):
        """
        :param cli_path: Path to the higgsfield executable (default is 'higgsfield' in PATH).
        :param dry_run: If True, uses dummy videos for testing without calling the real CLI.
        :param dummy_video_path: Path to a placeholder video file used in dry-run mode.
        """
        self.cli_path = cli_path
        self.dry_run = dry_run
        self.dummy_video_path = dummy_video_path

    def generate_video(self, prompt: str, output_path: str, avatar_image_path: Optional[str] = None) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        if self.dry_run:
            print(f"[Dry-Run] Mocking Higgsfield video generation for prompt: '{prompt}'")
            if self.dummy_video_path and os.path.exists(self.dummy_video_path):
                shutil.copy(self.dummy_video_path, output_path)
            else:
                # Create a simple 3-second black/dummy video if no dummy video exists (using moviepy or simply copying a sample)
                # For safety, let's create a minimal file or download/copy one.
                # Since we have moviepy installed, we can generate a 3-second black clip if dummy_video_path is missing.
                try:
                    from moviepy import ColorClip
                    clip = ColorClip(size=(640, 480), color=(50, 50, 50), duration=5)
                    clip.write_videofile(output_path, fps=24, logger=None)
                except Exception as e:
                    # Fallback to creating a dummy empty file if moviepy is not built yet
                    with open(output_path, "wb") as f:
                        f.write(b"\x00" * 1000)
            return output_path

        # Construct Higgsfield command
        # Expected command format: higgsfield generate video --prompt "..." --output "..."
        # If avatar image reference is provided: --image "..." or similar.
        cmd = [self.cli_path, "generate", "video", "--prompt", prompt, "--output", output_path]
        
        if avatar_image_path:
            # We assume --image is the flag for image-to-video / character reference in Higgsfield CLI
            # Make sure paths are double-quoted or passed cleanly via list.
            cmd.extend(["--image", avatar_image_path])

        print(f"[*] Running Higgsfield CLI command: {' '.join(cmd)}")
        
        try:
            # Run command, capture stdout and stderr
            result = subprocess.run(
                cmd,
                check=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                text=True,
                shell=True # Shell=True is usually safer on Windows for globally installed CLI packages
            )
            print(f"[+] Higgsfield CLI stdout: {result.stdout}")
            if result.stderr:
                print(f"[!] Higgsfield CLI stderr: {result.stderr}")
        except subprocess.CalledProcessError as e:
            print(f"[-] Higgsfield CLI execution failed: {e}")
            print(f"[-] Command output: {e.stdout}")
            print(f"[-] Command error: {e.stderr}")
            raise RuntimeError(f"Higgsfield CLI error: {e.stderr or e.stdout}")

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise RuntimeError("Higgsfield CLI finished but the output video file was not created or is empty.")

        return output_path
