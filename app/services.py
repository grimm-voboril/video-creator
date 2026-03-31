import httpx
from app.config import settings


async def call_tts(text: str, voice: str = "default") -> bytes:
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.tts_service_url}/tts/generate",
            json={"text": text, "voice": voice},
        )
        response.raise_for_status()
        return response.content


async def call_tts_with_timestamps(text: str, voice: str = "default") -> dict:
    async with httpx.AsyncClient(timeout=120.0) as client:
        response = await client.post(
            f"{settings.tts_service_url}/tts/generate-with-timestamps",
            json={"text": text, "voice": voice},
        )
        response.raise_for_status()
        return response.json()


async def call_image_service(title: str, subreddit: str) -> bytes:
    async with httpx.AsyncClient(timeout=60.0) as client:
        response = await client.post(
            f"{settings.image_service_url}/images/generate",
            json={"title": title, "subreddit": subreddit},
        )
        response.raise_for_status()
        return response.content


async def get_next_story() -> dict:
    async with httpx.AsyncClient() as client:
        response = await client.get(f"{settings.story_fetcher_url}/stories/next")
        response.raise_for_status()
        return response.json()


async def mark_story_used(story_id: int) -> None:
    async with httpx.AsyncClient() as client:
        await client.post(f"{settings.story_fetcher_url}/stories/{story_id}/used")
