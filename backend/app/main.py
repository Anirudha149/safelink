from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api import routes

app = FastAPI(
    title="SafeLink API",
    description="Personal digital safety assistant - risk assessment for suspicious URLs and messages",
    version="0.1.0",
)

# Enable CORS for frontend development
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API routes
app.include_router(routes.router)

@app.get("/")
async def root():
    return {"message": "SafeLink API is running", "version": "0.1.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}