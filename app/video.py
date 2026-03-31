import os
import random
from pathlib import Path
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    ImageClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
)
from app.config import settings


def select_background_videos(duration: float) -> list[str]:
    """Select random background videos to fill the needed duration."""
    bg_dir = Path(settings.background_videos_dir)
    if not bg_dir.exists():
        bg_dir.mkdir(parents=True)
        return []

    videos = list(bg_dir.glob("*.mp4"))
    if not videos:
        return []

    selected = []
    total = 0.0
    while total < duration and videos:
        video = random.choice(videos)
        selected.append(str(video))
        clip = VideoFileClip(str(video))
        total += clip.duration
        clip.close()

    return selected


def create_video(
    audio_path: str,
    image_path: str,
    subtitle_path: str,
    output_path: str,
) -> str:
    """Assemble final video from components."""
    os.makedirs(os.path.dirname(output_path), exist_ok=True)

    audio = AudioFileClip(audio_path)
    duration = audio.duration

    # Get background videos
    bg_videos = select_background_videos(duration)
    if bg_videos:
        clips = [VideoFileClip(v).resize((1080, 1920)) for v in bg_videos]
        background = concatenate_videoclips(clips).subclip(0, duration)
    else:
        # Fallback: black background
        background = ImageClip(image_path).set_duration(duration).resize((1080, 1920))

    # Title image overlay (first 3 seconds)
    title_overlay = (
        ImageClip(image_path)
        .set_duration(3)
        .set_position("center")
        .resize(width=900)
    )

    final = CompositeVideoClip([background, title_overlay])
    final = final.set_audio(audio)
    final.write_videofile(output_path, fps=30, codec="libx264", audio_codec="aac")

    # Cleanup
    audio.close()
    for c in clips if bg_videos else []:
        c.close()

    return output_path
