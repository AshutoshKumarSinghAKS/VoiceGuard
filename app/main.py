
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from fastapi import Request

from app.api.transcript import router as transcript_router

app = FastAPI(
    title="VoiceGuard",
    description="AI Voice Agent Safety & Invariant Verification",
    version="0.2.0",
)

# Frontend assets
app.mount("/static", StaticFiles(directory="app/static"), name="static")

templates = Jinja2Templates(directory="app/templates")


@app.get("/")
def dashboard(request: Request):
    return templates.TemplateResponse(
        request=request,
        name="index.html",
        context={},
    )


@app.get("/health")
def health_check():
    return {"status": "healthy"}


app.include_router(transcript_router)
