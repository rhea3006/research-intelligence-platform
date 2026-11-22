from fastapi import FastAPI
from contextlib import asynccontextmanager
from fastapi.middleware.cors import CORSMiddleware
from ingestion.scheduler import (start_scheduler, stop_scheduler)
from api.routes.saved_papers import router as saved_papers_router
from api.routes import (search_router, papers_router, workspace_router)
from api.routes.auth import router as auth_router
from api.routes import analyses
from contextlib import asynccontextmanager

@asynccontextmanager
async def lifespan(app):
    print("🚀 Starting Research Intelligence Platform...")
    start_scheduler()
    yield
    stop_scheduler()
    print("🛑 Shutting down Research Intelligence Platform...")

app = FastAPI(
    title="Research Intelligence Platform",
    lifespan=lifespan,
) #object of FastAPI class, this will represent the entire backend application

app.include_router(search_router)
app.include_router(papers_router)
app.include_router(workspace_router)
app.include_router(analyses.router)
app.include_router(auth_router)
app.include_router(saved_papers_router)

app.add_middleware(CORSMiddleware,
                allow_origins=["http://localhost:5173","http://127.0.0.1:5173",
                               "https://research-intelligence-platform-iota.vercel.app",],
                allow_credentials=True,allow_methods=["*"],allow_headers=["*"],)

@app.get("/") # this is root route, whenever the browser visits a particular url, it sends a HTTP request which is get, it tells to run the function below.
def home(): # fastAPI knows whenver we have a GET call, go to home function
    return{"message": "Research Intelligence Platform API"} # FastAPI automatically converts dictionaries into JSON, so it sends it back to the browser.



