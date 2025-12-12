from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .routes.voice import router as voice_router

app = FastAPI(title="Voice Order Agent API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Use POST /voice/chat or open /docs"
    }

app.include_router(voice_router, prefix="/voice")
