from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import asyncio
from loguru import logger
import sys

from app.config import settings
from app.database import engine, Base
from app.api import auth_router, users_router, accounts_router, actions_router, jobs_router
from app.services.queue_service import QueueService
from app.database import get_db

# Configure logging
logger.remove()
logger.add(sys.stdout, level=settings.log_level)
logger.add(settings.log_file, rotation="10 MB", retention="7 days")

# Create database tables
Base.metadata.create_all(bind=engine)

# Background task for queue processing
queue_processor = None

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting TikTok SMM Panel Backend...")
    
    # Start queue processor
    global queue_processor
    db = next(get_db())
    queue_service = QueueService(db)
    queue_processor = asyncio.create_task(queue_service.start_queue_processor())
    
    yield
    
    # Shutdown
    logger.info("Shutting down TikTok SMM Panel Backend...")
    if queue_processor:
        queue_processor.cancel()
        try:
            await queue_processor
        except asyncio.CancelledError:
            pass

# Create FastAPI app
app = FastAPI(
    title="TikTok SMM Panel Backend",
    description="A secure and scalable backend system for TikTok automation",
    version="1.0.0",
    lifespan=lifespan
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure this properly for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth_router, prefix="/api/v1")
app.include_router(users_router, prefix="/api/v1")
app.include_router(accounts_router, prefix="/api/v1")
app.include_router(actions_router, prefix="/api/v1")
app.include_router(jobs_router, prefix="/api/v1")

# Root endpoint
@app.get("/")
async def root():
    """Root endpoint"""
    return {
        "message": "TikTok SMM Panel Backend",
        "version": "1.0.0",
        "status": "running"
    }

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint"""
    return {
        "status": "healthy",
        "timestamp": "2024-01-01T00:00:00Z"
    }

# Global exception handler
@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    """Global exception handler"""
    logger.error(f"Unhandled exception: {str(exc)}")
    return JSONResponse(
        status_code=500,
        content={"detail": "Internal server error"}
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    ) 