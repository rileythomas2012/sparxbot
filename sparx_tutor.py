#!/usr/bin/env python3
"""Get an answer to a maths or science question from a screenshot."""

import argparse
import os
import sys
from pathlib import Path

from google import genai
from google.genai import types


MODEL = "gemini-3.5-flash-lite"
SUPPORTED_IMAGE_TYPES = {
    ".jpg": "image/jpeg",
    ".jpeg": "image/jpeg",
    ".png": "image/png",
    ".webp": "image/webp",
}

TUTOR_PROMPT = """Read the maths or science question in this image and return only the
answer, with units where appropriate. Do not include an explanation. If part of the image
is unreadable or the question is ambiguous, briefly say what needs clarifying instead of
guessing. Do not claim to interact with the website or submit an answer."""


def get_answer(image_bytes: bytes, mime_type: str, api_key: str) -> str:
    client = genai.Client(api_key=api_key)
    response = client.models.generate_content(
        model=MODEL,
        contents=[
            TUTOR_PROMPT,
            types.Part.from_bytes(data=image_bytes, mime_type=mime_type),
        ],
    )
    if not response.text:
        raise RuntimeError("Gemini returned no answer.")
    return response.text


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Get the answer to a question in a screenshot."
    )
    parser.add_argument("image", type=Path, help="Path to a PNG, JPEG, or WebP screenshot")
    return parser.parse_args()


def main() -> int:
    args = parse_args()
    image_path = args.image

    if not image_path.is_file():
        print(f"Image file not found: {image_path}", file=sys.stderr)
        return 2

    mime_type = SUPPORTED_IMAGE_TYPES.get(image_path.suffix.lower())
    if mime_type is None:
        print("Unsupported image type. Use PNG, JPEG, or WebP.", file=sys.stderr)
        return 2

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        print("Set the GEMINI_API_KEY environment variable first.", file=sys.stderr)
        return 2

    image_bytes = image_path.read_bytes()
    print(get_answer(image_bytes, mime_type, api_key))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
