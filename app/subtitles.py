import json
from pathlib import Path


def generate_srt(timestamps: list[dict], output_path: str) -> str:
    """Generate SRT subtitle file from word-level timestamps.

    timestamps format: [{"word": "Hello", "start": 0.0, "end": 0.5}, ...]
    """
    srt_content = ""
    for i, entry in enumerate(timestamps, 1):
        start = format_timestamp(entry["start"])
        end = format_timestamp(entry["end"])
        srt_content += f"{i}\n{start} --> {end}\n{entry['word']}\n\n"

    Path(output_path).write_text(srt_content)
    return output_path


def format_timestamp(seconds: float) -> str:
    hours = int(seconds // 3600)
    minutes = int((seconds % 3600) // 60)
    secs = int(seconds % 60)
    millis = int((seconds % 1) * 1000)
    return f"{hours:02d}:{minutes:02d}:{secs:02d},{millis:03d}"
