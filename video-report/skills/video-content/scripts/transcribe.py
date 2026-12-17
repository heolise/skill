# /// script
# requires-python = ">=3.10"
# dependencies = ["faster-whisper==1.2.1", "av>=11,<19"]
# ///

"""Transcribe a local media file into a timestamped JSON document."""

# faster-whisper 1.2.1 uses a decoding argument removed by PyAV 19.

import argparse
import json
from pathlib import Path
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("media", type=Path, help="Path to a local audio or video file")
    parser.add_argument("--language", help="Speech language code, e.g. zh, or omit for detection")
    parser.add_argument("--model", default="small", help="Multilingual Whisper model (default: small)")
    parser.add_argument("--output", type=Path, help="Write UTF-8 JSON to this path instead of stdout")
    args = parser.parse_args()
    if not args.media.is_file():
        parser.error(f"Local file not found: {args.media}")
    if args.output and args.output.resolve() == args.media.resolve():
        parser.error("The JSON output must be separate from the input media")

    from faster_whisper import WhisperModel

    model = WhisperModel(args.model, device="cpu", compute_type="int8")
    segments, info = model.transcribe(str(args.media), language=args.language, vad_filter=True)
    document = {
        "source": args.media.name,
        "source_type": "local-asr",
        "model": args.model,
        "language": info.language,
        "duration_seconds": round(info.duration, 3),
        "segments": [
            {
                "start": round(max(0.0, segment.start), 3),
                "end": round(min(segment.end, info.duration), 3),
                "text": segment.text.strip(),
            }
            for segment in segments
            if segment.text.strip() and max(0.0, segment.start) < min(segment.end, info.duration)
        ],
    }

    result = json.dumps(document, ensure_ascii=False, indent=2) + "\n"
    if args.output:
        args.output.write_text(result, encoding="utf-8")
    else:
        sys.stdout.buffer.write(result.encode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
