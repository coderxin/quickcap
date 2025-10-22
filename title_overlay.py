from typing import Tuple

from moviepy.editor import TextClip, VideoFileClip, CompositeVideoClip
from moviepy.video.VideoClip import ColorClip


def _create_title_text(text: str, max_width: int) -> TextClip:
    return TextClip(
        text,
        fontsize=52,
        font="Arial-Bold",
        color="black",
        method="caption",
        size=(max_width, None),
        align="center",
    )


def create_title_clip(text: str, video_width: int, duration: float):
    max_text_width = int(video_width * 0.8)
    text_clip = _create_title_text(text, max_text_width)

    padding_x, padding_y = 40, 20
    bg_width = min(int(video_width * 0.9), text_clip.w + padding_x * 2)
    bg_height = text_clip.h + padding_y * 2

    bg = ColorClip(size=(bg_width, bg_height), color=(255, 255, 255)).set_opacity(1.0)

    # Position near top center with 30px margin
    title_y = 30

    composite = CompositeVideoClip(
        [
            bg.set_position(("center", title_y)),
            text_clip.set_position(("center", title_y + (bg_height - text_clip.h) // 2)),
        ],
        size=(video_width, bg_height + title_y),
    ).set_duration(duration)

    return composite


def add_title_overlay(video_path: str, title_text: str) -> VideoFileClip:
    base = VideoFileClip(video_path)
    title = create_title_clip(title_text, video_width=base.w, duration=base.duration)

    overlay = title.set_position(("center", 0))

    composed = CompositeVideoClip([base, overlay], size=(base.w, base.h))
    composed = composed.set_duration(base.duration)

    return composed
