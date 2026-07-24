from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    """Describes this API and lists its main endpoints."""
    return {
        "name": "Task API",
        "version": "1.0",
        "endpoints": ["/tasks"],
    }


@app.get("/health")
def health_check():
    """Used to confirm the server is alive and responding."""
    return {"status": "ok"}
