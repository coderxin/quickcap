"""
Video Transcription and Captioning Script
Processes video files to add title and synchronized captions
"""

import argparse
from pathlib import Path

from title_overlay import add_title_overlay
from transcriber import transcribe_video
from caption_generator import add_captions_to_video


def main():
    parser = argparse.ArgumentParser(description="Add title and captions to video")
    parser.add_argument("video_path", type=str, help="Path to input video")
    parser.add_argument("title", type=str, help="Title text to display")
    parser.add_argument(
        "-o",
        "--output",
        type=str,
        help="Output video path (default: input_captioned.mp4)",
    )
    parser.add_argument(
        "--api-key",
        type=str,
        help="API key for transcription service (unused for local whisper)",
    )
    parser.add_argument(
        "--words-per-caption",
        type=int,
        default=3,
        help="Number of words per caption (default: 3)",
    )
    parser.add_argument(
        "--model",
        type=str,
        default="base",
        help="Whisper model size: tiny, base, small, medium, large",
    )

    args = parser.parse_args()

    input_path = Path(args.video_path)
    if not input_path.exists():
        raise SystemExit(f"Input video not found: {input_path}")

    # Step 1: Transcribe video
    print("Transcribing video...")
    transcript = transcribe_video(str(input_path), api_key=args.api_key, model=args.model)

    # Step 2: Add title overlay
    print("Adding title...")
    video_with_title = add_title_overlay(str(input_path), args.title)

    # Step 3: Add captions and write output
    print("Adding captions and rendering...")
    output_path = args.output or str(input_path.with_name(input_path.stem + "_captioned.mp4"))

    add_captions_to_video(
        video_with_title,
        transcript,
        output_path,
        words_per_caption=args.words_per_caption,
    )

    print(f"✅ Video processed successfully: {output_path}")


if __name__ == "__main__":
    main()
