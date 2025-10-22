# Video Caption Generator

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

## Usage

Basic:
```bash
python video_caption_generator.py my_video.mp4 "My Title"
```

Custom output and words per caption:
```bash
python video_caption_generator.py my_video.mp4 "My Title" -o output.mp4 --words-per-caption 4
```

Choose Whisper model size:
```bash
python video_caption_generator.py my_video.mp4 "My Title" --model small
```

## Notes
- Uses local Whisper (openai-whisper). Ensure ffmpeg is installed on your system.
- Output uses H.264 video and AAC audio.
