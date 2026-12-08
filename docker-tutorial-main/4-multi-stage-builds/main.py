from fastapi import FastAPI
import os 
from pathlib import Path

app = FastAPI(title="hit-api")

DATA_DIR =Path(os.getenv("DATA_DIR", "data"))
COUNT_FILE = DATA_DIR / "count.txt"

def read_count() -> int:
    if COUNT_FILE.exists():
        return int(COUNT_FILE.read_text())
    return 0

@app.get("/")
# Root Endpoint
def root():
    return {"message": "Hello from inside a container!"}


@app.get("/health")
# Health point check
def health():
    return {"status": "ok"}

@app.get("/count")
def count():
    """Increment the counter, save it to a file, return it."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    new_count = read_count() + 1
    COUNT_FILE.write_text(str(new_count))
    return {"count": new_count, "stored_in": str(COUNT_FILE)}