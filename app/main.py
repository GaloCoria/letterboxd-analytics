from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes_analysis import router as analysis_router

app = FastAPI(
    title="Letterboxd Analytics API",
    description="Backend para procesamiento de exports de Letterboxd y cruce con TMDB",
    version="0.1.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(analysis_router)

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "ok"}