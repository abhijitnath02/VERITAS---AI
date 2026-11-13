from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.routes.factcheck import router as factcheck_router
from backend.routes.history import router as history_router


app = FastAPI(
    title="VeritasAI",
    description="Evidence-Based LLM Hallucination Detection System",
    version="1.0.0"
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173"
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(factcheck_router)
app.include_router(history_router)

@app.get("/")
def root():
    return {
        "message": "VeritasAI backend is running"
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "service": "VeritasAI Backend"
    }