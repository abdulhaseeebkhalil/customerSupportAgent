from typing import Optional
import tempfile
from pathlib import Path

import whisper

# Load model once at import-time for speed (tiny/base are good for demos)
# Options: tiny, base, small, medium, large
_MODEL_NAME = "base"
_model = whisper.load_model(_MODEL_NAME)

def transcribe_wav_bytes(audio_bytes: bytes, language: Optional[str] = None) -> str:
    """
    Expects WAV/MP3/M4A bytes. Writes to temp file for whisper to read.
    Returns transcribed text.
    """
    suffix = ".wav"  # best if you send wav from frontend
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as f:
        f.write(audio_bytes)
        tmp_path = Path(f.name)

    try:
        result = _model.transcribe(str(tmp_path), language=language)
        text = (result.get("text") or "").strip()
        return text
    finally:
        try:
            tmp_path.unlink(missing_ok=True)
        except Exception:
            pass
