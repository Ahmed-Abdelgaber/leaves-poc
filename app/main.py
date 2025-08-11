from fastapi import FastAPI
from app.routers import leaves

app = FastAPI(title="Leave POC API")

@app.get("/health")
async def health():
    return {"status": "ok"}

app.include_router(leaves.router)