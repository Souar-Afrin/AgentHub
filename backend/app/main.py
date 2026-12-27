from fastapi import FastAPI
from app.api.chat import router

app = FastAPI(title="AgentHub API", version="0.1.0")

app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "healthy"}