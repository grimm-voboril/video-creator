from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    supabase_url: str
    supabase_key: str
    tts_service_url: str = "http://localhost:8002"
    image_service_url: str = "http://localhost:8003"
    story_fetcher_url: str = "http://localhost:8001"
    background_videos_dir: str = "./backgrounds"
    output_dir: str = "./output"

    class Config:
        env_file = ".env"


settings = Settings()
