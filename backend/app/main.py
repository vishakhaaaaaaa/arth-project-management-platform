from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database import Base, engine
from .routers import auth, projects, tasks

Base.metadata.create_all(bind=engine)
app = FastAPI(title="ARTH Project Management API", version="1.0.0", description="Project and task management with centralized policy-based access control.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_credentials=True, allow_methods=["*"], allow_headers=["*"])
app.include_router(auth.router)
app.include_router(projects.router)
app.include_router(tasks.router)

@app.get("/health", tags=["Health"])
def health():
    return {"status": "ok", "service": "arth-api"}

@app.get("/", tags=["Health"])
def root():
    return {"message": "ARTH Project Management API", "docs": "/docs"}
