import subprocess
import os
import shutil
import json
import urllib.request
from typing import Optional
from pathlib import Path
from core.ports.video_gen import VideoGenPort

class HiggsfieldVideoGenAdapter(VideoGenPort):
    def __init__(self, cli_path: str = "higgsfield", dry_run: bool = False, dummy_video_path: Optional[str] = None, model_name: str = "seedance_2_0"):
        """
        :param cli_path: Path to the higgsfield executable (default is 'higgsfield' in PATH).
        :param dry_run: If True, uses dummy videos for testing without calling the real CLI.
        :param dummy_video_path: Path to a placeholder video file used in dry-run mode.
        :param model_name: Higgsfield model name to use for generation (default is 'seedance_2_0').
        """
        self.cli_path = cli_path
        self.dry_run = dry_run
        self.dummy_video_path = dummy_video_path
        self.model_name = model_name

    def generate_video(self, prompt: str, output_path: str, avatar_image_path: Optional[str] = None) -> str:
        Path(output_path).parent.mkdir(parents=True, exist_ok=True)

        if self.dry_run:
            print(f"[Dry-Run] Mocking Higgsfield video generation with model '{self.model_name}' for prompt: '{prompt[:60]}...'")
            if self.dummy_video_path and os.path.exists(self.dummy_video_path):
                shutil.copy(self.dummy_video_path, output_path)
            else:
                # Create a simple 5-second black/dummy video if no dummy video exists (using moviepy)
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
        # Expected command format: higgsfield generate create <model> --prompt "..." --wait --json [--image "..."]
        cmd = [self.cli_path, "generate", "create", self.model_name, "--prompt", prompt, "--wait", "--json"]
        
        if avatar_image_path:
            # Pass image for talking head consistency/reference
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
            stdout_str = result.stdout
            if result.stderr:
                print(f"[!] Higgsfield CLI stderr: {result.stderr}")
        except subprocess.CalledProcessError as e:
            print(f"[-] Higgsfield CLI execution failed: {e}")
            print(f"[-] Command output: {e.stdout}")
            print(f"[-] Command error: {e.stderr}")
            raise RuntimeError(f"Higgsfield CLI error: {e.stderr or e.stdout}")

        # Parse JSON output from Higgsfield CLI to find result_url
        try:
            data = json.loads(stdout_str.strip())
        except Exception as e:
            # Fallback: find the first '{' and last '}' to extract JSON in case of extra console logs
            start_idx = stdout_str.find("{")
            end_idx = stdout_str.rfind("}")
            if start_idx != -1 and end_idx != -1:
                try:
                    data = json.loads(stdout_str[start_idx:end_idx+1])
                except Exception as inner_e:
                    raise RuntimeError(f"Failed to parse JSON from stdout. Error: {e}. Raw stdout:\n{stdout_str}")
            else:
                raise RuntimeError(f"No JSON object found in Higgsfield CLI stdout. Raw stdout:\n{stdout_str}")

        result_url = data.get("result_url")
        if not result_url:
            raise RuntimeError(f"Higgsfield job completed but result_url is missing from the output JSON. JSON data: {data}")

        # Download the generated video from the URL to output_path
        print(f"[*] Downloading generated video from Higgsfield: {result_url}")
        try:
            urllib.request.urlretrieve(result_url, output_path)
            print(f"[+] Download complete: {output_path}")
        except Exception as e:
            raise RuntimeError(f"Failed to download video from {result_url}: {e}")

        if not os.path.exists(output_path) or os.path.getsize(output_path) == 0:
            raise RuntimeError("Downloaded video file is empty or does not exist.")

        return output_path
