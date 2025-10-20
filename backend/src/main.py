from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.middleware.trustedhost import TrustedHostMiddleware

from src.core.config import settings
from src.api.cases import router as cases_router
from src.api.interviews import router as interviews_router
from src.api.reports import router as reports_router
from src.api.realtime_interview import router as realtime_router

# Create FastAPI app
app = FastAPI(
    title="AvoCase Prep API",
    description="AI-powered case interview practice platform (Demo)",
    version="1.0.0",
    docs_url="/docs" if settings.ENVIRONMENT == "development" else None,
    redoc_url="/redoc" if settings.ENVIRONMENT == "development" else None,
)

# Add CORS middleware - Cross Origin Resource sharing so that the frontend can access the backend
#includes all the api endpoints
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["GET", "POST", "PUT", "DELETE"],
    allow_headers=["*"],
)

# Add trusted host middleware for production
if settings.ENVIRONMENT == "production":
    app.add_middleware(
        TrustedHostMiddleware,
        allowed_hosts=settings.ALLOWED_HOSTS
    )

# Include API routers
app.include_router(cases_router, prefix="/api/cases", tags=["Cases"])
app.include_router(interviews_router, prefix="/api/interviews", tags=["Interviews"])
app.include_router(realtime_router, prefix="/api/interviews", tags=["Realtime Interviews"])
app.include_router(reports_router, prefix="/api/reports", tags=["Reports"])

@app.get("/")
async def root():
    return {"message": "AvoCase Prep API", "version": "1.0.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.ENVIRONMENT == "development"
    )
