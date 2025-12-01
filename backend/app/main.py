"""Main FastAPI application for Fraud Detection Analysis Tool."""

from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from .config import get_settings
from .database import init_db
from .services.cache import cache_service
from .routers import (
    transactions_router,
    alerts_router,
    clients_router,
    chat_router,
    analytics_router,
    search_router,
)

settings = get_settings()


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan events."""
    # Startup
    print("🚀 Starting Fraud Detection Analysis Tool...")
    
    # Initialize database
    await init_db()
    print("✅ Database initialized")
    
    # Connect to Redis
    await cache_service.connect()
    if cache_service.is_connected:
        print("✅ Redis cache connected")
    else:
        print("⚠️ Redis not available - caching disabled")
    
    yield
    
    # Shutdown
    await cache_service.disconnect()
    print("👋 Shutting down...")


# Create FastAPI app
app = FastAPI(
    title=settings.APP_NAME,
    description="""
    ## Interactive Fraud Analysis Tool
    
    AI-powered fraud detection and analysis platform for financial analysts.
    
    ### Features
    - **Real-time Transaction Processing**: Monitor and analyze transactions
    - **AI-Powered Analysis**: Use Azure OpenAI for intelligent fraud detection
    - **Interactive Chat**: Get AI assistance for fraud investigation
    - **Dashboard Analytics**: Visualize fraud trends and patterns
    - **Full-text Search**: Search transactions and alerts with Azure AI Search
    
    ### Architecture
    - Azure SQL DB for data storage
    - Azure OpenAI for intelligent analysis
    - Azure AI Search for full-text search
    - Azure Cache for Redis for performance
    """,
    version=settings.API_VERSION,
    lifespan=lifespan,
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Configure for production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(transactions_router, prefix="/api/v1")
app.include_router(alerts_router, prefix="/api/v1")
app.include_router(clients_router, prefix="/api/v1")
app.include_router(chat_router, prefix="/api/v1")
app.include_router(analytics_router, prefix="/api/v1")
app.include_router(search_router, prefix="/api/v1")


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.API_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    return {
        "status": "healthy",
        "cache_connected": cache_service.is_connected,
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.DEBUG,
    )

