
from fastapi import FastAPI

from app.api.transcript import router as transcript_router

app = FastAPI(
    title="VoiceGuard",
    description="AI Voice Agent Safety & Invariant Verification",
    version="0.2.0",
)


@app.get("/")
def root():
    return {
        "project": "VoiceGuard",
        "message": "VoiceGuard API is running",
    }


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(transcript_router)
