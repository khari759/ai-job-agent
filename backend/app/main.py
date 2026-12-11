from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api.routes import jobs, resumes, matches, discovery

app = FastAPI(
    title="AI Job Hunting Agent",
    description="Personal AI-powered job search assistant",
    version="1.0.0",
)

# Allow the local React/Vite development server to access FastAPI.
app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
async def root():
    return {
        "message": "Welcome to AI Job Hunting Agent",
        "status": "running",
    }


@app.get("/health")
async def health_check():
    return {
        "status": "healthy",
        "application": "AI Job Agent",
    }


app.include_router(jobs.router, prefix="/api")
app.include_router(resumes.router, prefix="/api")
app.include_router(matches.router, prefix="/api")
app.include_router(discovery.router, prefix="/api")