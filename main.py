import os
import psycopg
from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI()

DATABASE_URL = os.getenv("DATABASE_URL")


def get_connection():
    return psycopg.connect(DATABASE_URL)


def init_db():
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS applications (
                id SERIAL PRIMARY KEY,
                company TEXT NOT NULL,
                role TEXT NOT NULL,
                status TEXT NOT NULL DEFAULT 'saved'
            )
            """
        )


init_db()


class Application(BaseModel):
    company: str
    role: str
    status: str = "saved"


@app.get("/")
def root():
    return {"message": "DevOps Portfolio API", "environment": os.getenv("APP_ENV", "dev")}

@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/applications")
def create_application(application: Application):
    with get_connection() as conn:
        row = conn.execute(
            "INSERT INTO applications (company, role, status) VALUES (%s, %s, %s) RETURNING id, company, role, status",
            (application.company, application.role, application.status),
        ).fetchone()
    return {"id": row[0], "company": row[1], "role": row[2], "status": row[3]}


@app.get("/applications")
def list_applications():
    with get_connection() as conn:
        rows = conn.execute(
            "SELECT id, company, role, status FROM applications ORDER BY id"
        ).fetchall()
    return [
        {"id": row[0], "company": row[1], "role": row[2], "status": row[3]}
        for row in rows
    ]