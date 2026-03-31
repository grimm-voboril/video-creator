import os
import random
from moviepy.editor import (
    VideoFileClip,
    AudioFileClip,
    ImageClip,
    TextClip,
    CompositeVideoClip,
    concatenate_videoclips,
)

def select_background_videos(duration: float) -> list[str]:
    """Select random background videos from DB to fill the needed duration."""
    from app.database import supabase

    result = supabase.table("background_videos").select("*").execute()
    available = result.data
    if not available:
        return []

    selected = []
    total = 0.0
    while total < duration and available:
        video = random.choice(available)
        selected.append(video["file_path"])
        total += video["duration"]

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
