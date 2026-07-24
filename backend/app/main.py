from fastapi import FastAPI

app = FastAPI(
    title="LifeCore-AI Backend API",
    description="Backend microservice for LifeCore-AI platform",
    version="0.1.0"
)

@app.get("/")
def read_root():
    return {
        "status": "online",
        "service": "LifeCore-AI Backend",
        "version": "0.1.0"
    }

@app.get("/health")
def health_check():
    return {"status": "healthy"}
