from fastapi import FastAPI

app = FastAPI(title="hit-api")


@app.get("/")
def root():
    return {"message": "Hello from inside a container!"}


@app.get("/health")
# Health point check
def health():
    return {"status": "ok"}
