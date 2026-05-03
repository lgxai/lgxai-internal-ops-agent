import os
import time
from pathlib import Path
from collections import defaultdict

from fastapi import FastAPI, Request, HTTPException, Depends
from fastapi.responses import HTMLResponse
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel
from jinja2 import Environment, FileSystemLoader
import secrets
from dotenv import load_dotenv

load_dotenv(Path(__file__).parent.parent.parent.parent / ".env")

from .agent import run_agent

app = FastAPI()
security = HTTPBasic()

TEMPLATES_DIR = Path(__file__).parent / "templates"
jinja_env = Environment(loader=FileSystemLoader(str(TEMPLATES_DIR)))

DIRECTOR_PASSWORD = os.environ.get("DIRECTOR_PASSWORD", "apex-director-2024")

# Simple in-memory rate limiter: max 20 requests per minute per IP
_rate_store: dict[str, list[float]] = defaultdict(list)

def check_rate_limit(request: Request):
    ip = request.client.host
    now = time.time()
    window = [t for t in _rate_store[ip] if now - t < 60]
    if len(window) >= 20:
        raise HTTPException(status_code=429, detail="Too many requests. Wait a minute.")
    window.append(now)
    _rate_store[ip] = window

def require_director(credentials: HTTPBasicCredentials = Depends(security)):
    correct = secrets.compare_digest(credentials.password, DIRECTOR_PASSWORD)
    if not correct:
        raise HTTPException(
            status_code=401,
            detail="Incorrect password",
            headers={"WWW-Authenticate": "Basic"},
        )
    return credentials


class ChatRequest(BaseModel):
    message: str
    role: str
    history: list[dict] = []


@app.get("/staff", response_class=HTMLResponse)
async def staff_ui():
    template = jinja_env.get_template("staff.html")
    return template.render()


@app.get("/director", response_class=HTMLResponse)
async def director_ui(credentials: HTTPBasicCredentials = Depends(require_director)):
    template = jinja_env.get_template("director.html")
    return template.render()


@app.post("/chat")
async def chat(request: Request, body: ChatRequest):
    check_rate_limit(request)
    if body.role not in ("staff", "director"):
        raise HTTPException(status_code=400, detail="role must be 'staff' or 'director'")
    result = run_agent(body.message, body.role, body.history)
    return result
