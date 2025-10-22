from typing import List, Dict, Any
from dataclasses import dataclass

from moviepy.editor import TextClip, CompositeVideoClip
from moviepy.video.VideoClip import ColorClip


@dataclass
class CaptionItem:
    text: str
    start: float
    end: float


def group_words_into_captions(words: List[Dict[str, Any]], words_per_caption: int = 3) -> List[CaptionItem]:
    tokens: List[Dict[str, Any]] = [w for w in words if w.get("word")]
    if words_per_caption < 1:
        words_per_caption = 3

    captions: List[CaptionItem] = []
    i = 0
    while i < len(tokens):
        chunk = tokens[i : i + words_per_caption]
        text = " ".join(w["word"].strip() for w in chunk).strip()
        start = float(chunk[0]["start"]) if chunk else 0.0
        end = float(chunk[-1]["end"]) if chunk else start
        captions.append(CaptionItem(text=text, start=start, end=end))
        i += words_per_caption
    return captions


def _create_styled_text_clip(text: str, font_size: int, font: str, color: str, stroke_color: str | None = None, stroke_width: int = 0):
    return TextClip(
        text,
        fontsize=font_size,
        font=font,
        color=color,
        stroke_color=stroke_color,
        stroke_width=stroke_width,
        method="caption",
        align="center",
        size=None,
    )


def create_caption_clip(text: str, start: float, end: float, video_width: int, video_height: int):
    # Base text clip
    text_clip = _create_styled_text_clip(
        text=text,
        font_size=44,
        font="Arial-Bold",
        color="black",
    )

    padding_x, padding_y = 30, 18
    bg_width = min(int(video_width * 0.9), text_clip.w + padding_x * 2)
    bg_height = text_clip.h + padding_y * 2

    # Semi-transparent white background
    bg = ColorClip(size=(bg_width, bg_height), color=(255, 255, 255))
    bg = bg.set_opacity(0.9)

    # Center text on background
    text_pos = ("center", "center")
    composite = CompositeVideoClip([bg.set_position(("center", video_height * 0.75 - bg_height // 2)), text_clip.set_position(("center", video_height * 0.75 - text_clip.h // 2))], size=(video_width, video_height))

    return composite.set_start(start).set_end(end)


def add_captions_to_video(video_clip, transcript: Dict[str, Any], output_path: str, words_per_caption: int = 3):
    segments = transcript.get("segments", [])

    caption_items: List[CaptionItem] = []
    for seg in segments:
        seg_words = seg.get("words", []) or []
        caption_items.extend(group_words_into_captions(seg_words, words_per_caption=words_per_caption))

    w, h = video_clip.w, video_clip.h

    caption_clips = [
        create_caption_clip(item.text, item.start, item.end, w, h)
        for item in caption_items
        if item.text
    ]

    composite = CompositeVideoClip([video_clip, *caption_clips])
    composite.write_videofile(
        output_path,
        codec="libx264",
        audio_codec="aac",
        temp_audiofile=None,
        remove_temp=True,
        threads=4,
    )

    return composite
