import os
import re
import shutil
import uuid
from fastapi import FastAPI, HTTPException, BackgroundTasks
from app.config import settings
from app.database import supabase
from app.services import (
    call_tts_with_timestamps,
    call_image_service,
    get_next_story,
    mark_story_used,
)
from app.subtitles import generate_srt
from app.video import create_video

app = FastAPI(title="Video Creator", version="1.0.0")


@app.get("/health")
def health():
    return {"status": "ok"}


async def process_video(story: dict, video_id: int):
    """Background task to create a video from a story."""
    try:
        supabase.table("videos").update({"status": "processing"}).eq("id", video_id).execute()

        video_uuid = str(uuid.uuid4())
        output_dir = os.path.join(settings.output_dir, video_uuid)
        os.makedirs(output_dir, exist_ok=True)

        # 1. Generate TTS with timestamps
        tts_result = await call_tts_with_timestamps(story["content"])
        audio_path = os.path.join(output_dir, "audio.wav")
        with open(audio_path, "wb") as f:
            f.write(bytes.fromhex(tts_result["audio_hex"]))

        # 2. Generate title image
        image_bytes = await call_image_service(story["title"], story.get("genre", "story"))
        image_path = os.path.join(output_dir, "title.png")
        with open(image_path, "wb") as f:
            f.write(image_bytes)

        # 3. Generate subtitles
        subtitle_path = os.path.join(output_dir, "subtitles.srt")
        generate_srt(tts_result["timestamps"], subtitle_path)

        # 4. Create video
        video_path = os.path.join(output_dir, "final.mp4")
        create_video(audio_path, image_path, subtitle_path, video_path)

        # 5. Copy to finished_videos folder
        finished_dir = os.path.join(settings.output_dir, "finished_videos")
        os.makedirs(finished_dir, exist_ok=True)
        safe_title = re.sub(r'[^\w\s-]', '', story["title"])[:60].strip()
        safe_title = re.sub(r'\s+', '_', safe_title)
        finished_path = os.path.join(finished_dir, f"{safe_title}_{video_id}.mp4")
        shutil.copy2(video_path, finished_path)

        # 6. Update database
        supabase.table("videos").update({
            "status": "completed",
            "tts_path": audio_path,
            "image_path": image_path,
            "video_path": finished_path,
            "subtitle_path": subtitle_path,
        }).eq("id", video_id).execute()

        await mark_story_used(story["id"])

    except Exception as e:
        supabase.table("videos").update({
            "status": "failed",
        }).eq("id", video_id).execute()
        raise


@app.post("/videos/create")
async def create_video_endpoint(background_tasks: BackgroundTasks):
    story = await get_next_story()
    if not story:
        raise HTTPException(status_code=404, detail="No stories available")

    result = supabase.table("videos").insert({
        "story_id": story["id"],
        "status": "queued",
    }).execute()
    video_id = result.data[0]["id"]

    background_tasks.add_task(process_video, story, video_id)
    return {"video_id": video_id, "story_id": story["id"], "status": "queued"}


@app.get("/videos/{video_id}")
def get_video_status(video_id: int):
    result = supabase.table("videos").select("*").eq("id", video_id).execute()
    if not result.data:
        raise HTTPException(status_code=404, detail="Video not found")
    return result.data[0]
