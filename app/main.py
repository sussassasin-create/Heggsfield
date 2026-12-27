import os, uuid, threading, subprocess, shutil, time
from pathlib import Path
from typing import Optional
from fastapi import FastAPI, UploadFile, File, Form, BackgroundTasks
from fastapi.responses import HTMLResponse, FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "outputs"
UPLOADS = ROOT / "uploads"
OUT.mkdir(exist_ok=True); UPLOADS.mkdir(exist_ok=True)
app = FastAPI(title="Free AI Video Studio")
app.mount("/static", StaticFiles(directory=ROOT / "app" / "static"), name="static")

jobs = {}
lock = threading.Lock()

class GenerateRequest(BaseModel):
    mode: str
    prompt: str
    duration: int
    aspect_ratio: str = "16:9"
    image_name: Optional[str] = None
    engine: str = "auto"

def ffmpeg():
    path = shutil.which("ffmpeg")
    if not path:
        raise RuntimeError("FFmpeg was not found. Install FFmpeg and restart the app.")
    return path

def make_video(job_id, req):
    work = ROOT / "temp" / job_id
    work.mkdir(parents=True, exist_ok=True)
    try:
        jobs[job_id]["status"] = "Preparing generation"
        from video_engine import generate_scene_clips
        result = generate_scene_clips(req, work, jobs[job_id])
        dest = OUT / f"{job_id}.mp4"
        jobs[job_id]["status"] = "Assembling final MP4"
        cmd = [ffmpeg(), "-y", "-f", "concat", "-safe", "0", "-i", str(result),
               "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", "24",
               "-movflags", "+faststart", str(dest)]
        subprocess.run(cmd, check=True, capture_output=True, text=True)
        jobs[job_id].update(status="completed", progress=100, file=f"/download/{job_id}",
                            message="Your MP4 is ready.")
    except Exception as e:
        jobs[job_id].update(status="failed", message=str(e))
    finally:
        shutil.rmtree(work, ignore_errors=True)

@app.get("/", response_class=HTMLResponse)
def home():
    return (ROOT / "app" / "static" / "index.html").read_text(encoding="utf-8")

@app.post("/api/generate")
def generate(req: GenerateRequest, background: BackgroundTasks):
    if req.mode not in ("text", "image"):
        return JSONResponse({"error":"Choose text-to-video or image-to-video."}, status_code=400)
    if not req.prompt.strip():
        return JSONResponse({"error":"Enter a prompt."}, status_code=400)
    if not 10 <= req.duration <= 1200:
        return JSONResponse({"error":"Video duration must be between 10 seconds and 20 minutes."}, status_code=400)
    if req.mode == "image":
        if not req.image_name or not (UPLOADS / req.image_name).is_file():
            return JSONResponse({"error":"Upload an image for image-to-video."}, status_code=400)
    job_id = uuid.uuid4().hex[:12]
    jobs[job_id] = {"status":"queued", "progress":0, "message":"Waiting to start"}
    background.add_task(make_video, job_id, req)
    return {"job_id":job_id}

@app.post("/api/upload")
async def upload(image: UploadFile = File(...)):
    ext = Path(image.filename or "").suffix.lower()
    if ext not in (".png", ".jpg", ".jpeg", ".webp"):
        return JSONResponse({"error":"Upload a PNG, JPG, or WEBP image."}, status_code=400)
    name = uuid.uuid4().hex + ext
    data = await image.read()
    if len(data) > 15 * 1024 * 1024:
        return JSONResponse({"error":"Image must be 15 MB or smaller."}, status_code=400)
    (UPLOADS / name).write_bytes(data)
    return {"image_name":name}

@app.get("/api/status/{job_id}")
def status(job_id: str):
    if job_id not in jobs: return JSONResponse({"error":"Job not found"}, status_code=404)
    return jobs[job_id]

@app.get("/download/{job_id}")
def download(job_id: str):
    p = OUT / f"{job_id}.mp4"
    if not p.is_file(): return JSONResponse({"error":"Video is not ready."}, status_code=404)
    return FileResponse(p, media_type="video/mp4", filename="generated-video.mp4")

@app.get("/api/health")
def health():
    return {"ok":True, "ffmpeg":bool(shutil.which("ffmpeg"))}
