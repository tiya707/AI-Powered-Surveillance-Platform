from fastapi import FastAPI

from services.ingestion.routes.upload import router

app = FastAPI(title="Ingestion Service")

app.include_router(router)


@app.get("/health")
def health_check():
    return {"status": "ok"}