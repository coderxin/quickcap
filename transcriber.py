import os
from pathlib import Path
from typing import Dict, Any, List

from moviepy.editor import VideoFileClip

# Whisper local import (openai-whisper)
try:
    import whisper
except Exception as exc:  # pragma: no cover
    whisper = None  # type: ignore


def _extract_audio_to_wav(video_path: str, temp_dir: Path) -> Path:
    video = VideoFileClip(video_path)
    if video.audio is None:
        raise ValueError("Input video has no audio track")

    audio_path = temp_dir / (Path(video_path).stem + ".wav")
    # Use 16k mono WAV for better STT compatibility
    video.audio.write_audiofile(
        str(audio_path),
        fps=16000,
        nbytes=2,
        codec='pcm_s16le',
        ffmpeg_params=["-ac", "1"],
        verbose=False,
        logger=None,
    )
    video.close()
    return audio_path


def _ensure_model(model_name: str = "base"):
    if whisper is None:
        raise RuntimeError(
            "openai-whisper not installed. Install with `pip install openai-whisper`."
        )
    return whisper.load_model(model_name)


def _segments_to_schema(segments: List[Dict[str, Any]]) -> Dict[str, Any]:
    formatted_segments: List[Dict[str, Any]] = []
    for seg in segments:
        words = []
        for w in seg.get("words", []) or []:
            if w is None:
                continue
            # Some whisper builds return dict-like objects
            word_text = w.get("word") if isinstance(w, dict) else getattr(w, "word", None)
            start = w.get("start") if isinstance(w, dict) else getattr(w, "start", None)
            end = w.get("end") if isinstance(w, dict) else getattr(w, "end", None)
            if word_text is None or start is None or end is None:
                continue
            words.append({"start": float(start), "end": float(end), "word": str(word_text).strip()})

        formatted_segments.append(
            {
                "start": float(seg.get("start", 0.0)),
                "end": float(seg.get("end", 0.0)),
                "text": str(seg.get("text", "")).strip(),
                "words": words,
            }
        )

    return {"segments": formatted_segments}


def transcribe_video(video_path: str, api_key: str | None = None, model: str = "base") -> Dict[str, Any]:
    """
    Transcribe video using local Whisper model with word-level timestamps.
    Returns a dict with 'segments' containing timing and words.
    """
    path = Path(video_path)
    if not path.exists() or not path.is_file():
        raise FileNotFoundError(f"Video not found: {video_path}")

    temp_dir = Path(os.getenv("TMPDIR", "/tmp")).resolve()
    temp_dir.mkdir(parents=True, exist_ok=True)

    audio_wav = _extract_audio_to_wav(str(path), temp_dir)

    model_instance = _ensure_model(model)
    result = model_instance.transcribe(
        str(audio_wav),
        task="transcribe",
        word_timestamps=True,
        verbose=False,
    )

    # Cleanup temp audio
    try:
        os.remove(audio_wav)
    except OSError:
        pass

    segments = result.get("segments", []) or []
    return _segments_to_schema(segments)
