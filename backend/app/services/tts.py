def synthesize_to_audio_bytes(text: str) -> bytes:
    """
    For the free demo stack, we use browser SpeechSynthesis for TTS.
    So backend doesn't generate audio; return empty bytes.
    """
    return b""
