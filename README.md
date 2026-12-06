# Dubber: EN<->KM / ZH<->KM video dubbing

## Layout
- frontend/  Next.js (TypeScript) + Tailwind  (UI only)
- backend/   FastAPI API (uploads, jobs, projects)
- worker/    heavy media/AI jobs (FFmpeg, Demucs, ASR, TTS); pipeline.py is the headless prototype

## Step 1 setup
Frontend (run once, from this folder):
    npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir --no-import-alias
    cd frontend && npm run dev          # http://localhost:3000

Backend:
    cd backend
    python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
    pip install -r requirements.txt
    uvicorn app.main:app --reload       # http://localhost:8000/health

Git:
    git init && git add . && git commit -m "Step 1: project skeleton"
    (then create the GitHub repo and: git remote add origin <url> && git push -u origin main)

System tools needed later: ffmpeg (https://ffmpeg.org).
