from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

applications = []


class Application(BaseModel):
    company: str
    role: str
    status: str = "saved"


@app.get("/")
def root():
    return {"message": "Job application tracker API"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/applications")
def create_application(application: Application):
    applications.append(application)
    return application


@app.get("/applications")
def list_applications():
    return applications