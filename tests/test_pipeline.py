import pytest
from unittest.mock import MagicMock
from core.domain.entities import VideoConcept, VideoScript, GeneratedAssets
from core.use_cases.generate_video import GenerateVideoUseCase

def test_pipeline_orchestration():
    # Arrange
    mock_llm = MagicMock()
    mock_tts = MagicMock()
    mock_videogen = MagicMock()
    mock_assembler = MagicMock()

    concept = VideoConcept(
        theme="math is fun",
        angle="geometry tips",
        visual_description="a room with shapes",
        target_audience="kids"
    )
    script = VideoScript(
        concept=concept,
        voiceover_text="Belajar matematika!",
        visual_prompt="3D scene with shapes",
        caption_text="Math!"
    )

    mock_llm.generate_concept.return_value = concept
    mock_llm.generate_script.return_value = script
    mock_tts.generate_audio.return_value = "fake_audio.mp3"
    mock_videogen.generate_video.return_value = "fake_video.mp4"
    mock_assembler.merge_video_audio.return_value = "outputs/fake_final.mp4"

    use_case = GenerateVideoUseCase(
        llm_port=mock_llm,
        tts_port=mock_tts,
        video_gen_port=mock_videogen,
        assembler_port=mock_assembler,
        avatar_description="A cool teacher avatar",
        avatar_image_path="avatar.png"
    )

    # Act
    assets = use_case.execute(
        theme="math is fun",
        target_audience="kids",
        output_dir="outputs"
    )

    # Assert
    assert assets.audio_path == "fake_audio.mp3"
    assert assets.video_path == "fake_video.mp4"
    assert assets.output_path == "outputs/fake_final.mp4"
    
    mock_llm.generate_concept.assert_called_once_with("math is fun", "kids", "A cool teacher avatar")
    mock_llm.generate_script.assert_called_once_with(concept, "A cool teacher avatar")
    mock_tts.generate_audio.assert_called_once()
    mock_videogen.generate_video.assert_called_once_with("3D scene with shapes", "outputs\\temp\\geometry_tips_raw.mp4", "avatar.png")
    mock_assembler.merge_video_audio.assert_called_once()
