from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from Game1.endpoints import router as game1_router
from Game2.endpoints import router as game2_router
from Game3.endpoints import router as game3_router

app = FastAPI() 

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Allows all origins
    allow_credentials=True,
    allow_methods=["*"],  # Allows all methods
    allow_headers=["*"],  # Allows all headers
)


@app.get("/")
async def root():
    return RedirectResponse(url="/docs")


@app.get("/health")
async def health_check():
    """Health check endpoint to verify if the service is running."""
    return {"status": "ok"}

app.include_router(game1_router, prefix="/game1", tags=["Game 1"])
app.include_router(game2_router, prefix="/game2", tags=["Game 2"])
app.include_router(game3_router, prefix="/game3", tags=["Game 3"])