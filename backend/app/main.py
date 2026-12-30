from fastapi import FastAPI

from app.routers.documents import router as documents_router
from app.routers.patients import router as patients_router

app = FastAPI(title="CareFlow AI")

app.include_router(patients_router)
app.include_router(documents_router)