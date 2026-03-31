# Video Creator

Orchestrates TikTok video creation from Reddit stories.

## Setup

```bash
pip install -r requirements.txt
cp .env.example .env
# Add background videos to ./backgrounds/
```

## Run

```bash
uvicorn app.main:app --reload --port 8004
```

## Endpoints

- `GET /health` - Health check
- `POST /videos/create` - Create video from next available story
- `GET /videos/{video_id}` - Get video status
