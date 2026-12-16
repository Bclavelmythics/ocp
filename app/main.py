import os

from fastapi import FastAPI

app = FastAPI(title="python-cicd-poc")

VERSION = os.getenv("APP_VERSION", "dev")


@app.get("/")
def index() -> dict[str, str]:
    return {"message": "Hello from the pipeline POC with ArgoCD with versioning","version": VERSION}


@app.get("/healthz")
def healthz() -> dict[str, str]:
    return {"status": "ok"}
