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


def test_pipeline_all_in_one_orchestration():
    # Arrange
    mock_llm = MagicMock()
    mock_tts = MagicMock()
    mock_videogen = MagicMock()
    mock_assembler = MagicMock()

    concept = VideoConcept(
        theme="coding fun",
        angle="python tips",
        visual_description="a teacher character in 3d classroom",
        target_audience="kids"
    )
    script = VideoScript(
        concept=concept,
        voiceover_text="Belajar coding seru!",
        visual_prompt="3D scene with computers",
        caption_text="Python!"
    )

    mock_llm.generate_concept.return_value = concept
    mock_llm.generate_script.return_value = script
    mock_videogen.generate_video.return_value = "outputs/python_tips_final.mp4"

    use_case = GenerateVideoUseCase(
        llm_port=mock_llm,
        tts_port=mock_tts,
        video_gen_port=mock_videogen,
        assembler_port=mock_assembler,
        avatar_description="A cool teacher avatar",
        avatar_image_path="avatar.png",
        all_in_one=True
    )

    # Act
    assets = use_case.execute(
        theme="coding fun",
        target_audience="kids",
        output_dir="outputs"
    )

    # Assert
    assert assets.audio_path is None
    assert assets.video_path == "outputs/python_tips_final.mp4"
    assert assets.output_path == "outputs/python_tips_final.mp4"

    mock_llm.generate_concept.assert_called_once_with("coding fun", "kids", "A cool teacher avatar")
    mock_llm.generate_script.assert_called_once_with(concept, "A cool teacher avatar")
    mock_tts.generate_audio.assert_not_called()
    mock_assembler.merge_video_audio.assert_not_called()
    
    expected_prompt = (
        "Use the uploaded reference image as the exact character identity and visual reference. "
        "Keep the character consistent: A cool teacher avatar. "
        "Create a talking-head video, vertical format (9:16), matching the avatar style. "
        "The character is looking directly into the camera and talking.\n"
        "Dialogue in Indonesian:\n\"Belajar coding seru!\"\n"
        "Mouth movement must match the Indonesian words precisely."
    )
    mock_videogen.generate_video.assert_called_once_with(
        expected_prompt, 
        "outputs\\python_tips_final.mp4", 
        "avatar.png"
    )
