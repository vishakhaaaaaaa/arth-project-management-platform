from fastapi import FastAPI

app = FastAPI(title="ARTH Project Management API", version="0.1.0", description="Project and task management API with policy-based authorization.")

@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "arth-api"}
