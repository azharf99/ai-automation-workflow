import os
from typing import List, Optional
from pathlib import Path
from core.domain.entities import VideoConcept, VideoScript, GeneratedAssets
from core.ports.llm import LLMPort
from core.ports.tts import TTSPort
from core.ports.video_gen import VideoGenPort
from core.ports.assembler import VideoAssemblerPort

class GenerateVideoUseCase:
    def __init__(
        self,
        llm_port: LLMPort,
        tts_port: TTSPort,
        video_gen_port: VideoGenPort,
        assembler_port: VideoAssemblerPort,
        avatar_description: str,
        avatar_image_path: Optional[str] = None,
        all_in_one: bool = False
    ):
        self.llm_port = llm_port
        self.tts_port = tts_port
        self.video_gen_port = video_gen_port
        self.assembler_port = assembler_port
        self.avatar_description = avatar_description
        self.avatar_image_path = avatar_image_path
        self.all_in_one = all_in_one

    def execute_single(self, concept: VideoConcept, output_dir: str, voice_name: Optional[str] = None) -> GeneratedAssets:
        """
        Executes the generation pipeline for a single pre-defined VideoConcept.
        """
        out_path = Path(output_dir)
        temp_dir = out_path / "temp"
        temp_dir.mkdir(parents=True, exist_ok=True)

        print(f"[*] Generating script and Higgsfield visual prompt for concept: '{concept.angle[:40]}...'")
        script = self.llm_port.generate_script(concept, self.avatar_description)
        print(f"[+] Voiceover Script: {script.voiceover_text[:60]}...")
        print(f"[+] Higgsfield Prompt: {script.visual_prompt[:60]}...")

        # File paths
        safe_angle = "".join([c if c.isalnum() else "_" for c in concept.angle]).strip("_")[:30]
        audio_file = str(temp_dir / f"{safe_angle}_voice.mp3")
        video_file = str(temp_dir / f"{safe_angle}_raw.mp4")
        final_video_file = str(out_path / f"{safe_angle}_final.mp4")

        if self.all_in_one:
            # Higgsfield All-in-One mode constructs a talking avatar prompt
            combined_prompt = (
                f"Use the uploaded reference image as the exact character identity and visual reference. "
                f"Keep the character consistent: {self.avatar_description}. "
                f"Create a talking-head video, vertical format (9:16), matching the avatar style. "
                f"The character is looking directly into the camera and talking.\n"
                f"Dialogue in Indonesian:\n\"{script.voiceover_text}\"\n"
                f"Mouth movement must match the Indonesian words precisely."
            )
            print("[*] Generating all-in-one talking avatar video with Higgsfield...")
            video_path = self.video_gen_port.generate_video(
                combined_prompt,
                final_video_file,
                self.avatar_image_path
            )
            return GeneratedAssets(
                concept=concept,
                script=script,
                audio_path=None,
                video_path=video_path,
                output_path=video_path
            )

        print("[*] Generating voiceover audio...")
        audio_path = self.tts_port.generate_audio(script.voiceover_text, audio_file, voice_name)
        print(f"[+] Audio saved to: {audio_path}")

        print("[*] Generating video footage with Higgsfield...")
        video_path = self.video_gen_port.generate_video(
            script.visual_prompt, 
            video_file, 
            self.avatar_image_path
        )
        print(f"[+] Raw video saved to: {video_path}")

        print("[*] Merging audio and video tracks...")
        output_path = self.assembler_port.merge_video_audio(video_path, audio_path, final_video_file)
        print(f"[+] Final video successfully created at: {output_path}")

        return GeneratedAssets(
            concept=concept,
            script=script,
            audio_path=audio_path,
            video_path=video_path,
            output_path=output_path
        )

    def execute(self, theme: str, target_audience: str, output_dir: str, voice_name: Optional[str] = None) -> GeneratedAssets:
        """
        Generates a concept and processes a single video.
        """
        print(f"[*] Step 1: Generating video concept for theme '{theme}'...")
        concept = self.llm_port.generate_concept(theme, target_audience, self.avatar_description)
        print(f"[+] Concept generated: {concept.angle}")
        return self.execute_single(concept, output_dir, voice_name)

    def execute_bulk(self, theme: str, target_audience: str, output_dir: str, count: int, voice_name: Optional[str] = None) -> List[GeneratedAssets]:
        """
        Generates N distinct concepts and processes them all.
        """
        print(f"[*] Generating {count} distinct video concepts for theme '{theme}'...")
        concepts = self.llm_port.generate_concepts_bulk(theme, target_audience, self.avatar_description, count)
        print(f"[+] Successfully generated {len(concepts)} concepts.")

        results = []
        for idx, concept in enumerate(concepts, 1):
            print(f"\n==================================================")
            print(f"Processing Video Concept {idx}/{len(concepts)}")
            print(f"==================================================")
            try:
                asset = self.execute_single(concept, output_dir, voice_name)
                results.append(asset)
            except Exception as e:
                print(f"[-] Failed to process concept {idx}: {e}")
        
        return results
