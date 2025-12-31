from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from slowapi import _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from .database import engine, Base
from .routers import auth, users, projects, meetings, feed, files
from .rate_limit import limiter

# Create Tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="Pharma PM App",
    description="Project Management Application for Pharmaceutical Research",
    version="0.1.0"
)

# Rate limiting setup
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)

# CORS Middleware setup
origins = [
    "http://localhost:5173",  # Vite default port
    "http://localhost:3000",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(projects.router)
app.include_router(meetings.router)
app.include_router(feed.router)
app.include_router(files.router)

@app.get("/")
async def root():
    return {"message": "Welcome to Pharma PM API"}

@app.get("/health")
async def health_check():
    return {"status": "ok"}
