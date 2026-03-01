from fastapi import FastAPI
import uvicorn
from config.settings import settings
from controllers.routes import router


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION
)

# Include routers
app.include_router(router)


@app.get("/")
async def root():
    """Root endpoint."""
    return {
        "name": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running"
    }


if __name__ == "__main__":
    uvicorn.run(
        "main:app",
        host=settings.HOST,
        port=settings.PORT,
        reload=True
    )
