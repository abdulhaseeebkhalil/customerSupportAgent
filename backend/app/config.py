import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY", "").strip()
GROQ_MODEL = os.getenv("GROQ_MODEL", "llama-3.1-70b-versatile").strip()

if not GROQ_API_KEY:
    # Don’t crash import-time; we’ll validate at runtime when calling Groq.
    pass
