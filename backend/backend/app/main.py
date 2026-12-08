from fastapi import FastAPI

app = FastAPI(
    title="SafeLink API",
    description="Personal digital safety assistant - risk assessment for suspicious URLs and messages",
    version="0.1.0",
)

@app.get("/")
async def root():
    return {"message": "SafeLink API is running", "version": "0.1.0"}

@app.get("/health")
async def health_check():
    return {"status": "healthy"}
