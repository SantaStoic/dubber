# Dubber: Step 1 Setup Tutorial

Follow these in order. After each part there is a **Check** so you know it worked.

---

## Part 0: Install the tools (one time)

| Tool | Why | Get it | Check |
|---|---|---|---|
| Node.js 20+ | Frontend | https://nodejs.org (LTS) | `node -v` |
| Python 3.10+ | Backend | https://python.org | `python --version` |
| Git | Version control | https://git-scm.com | `git --version` |
| FFmpeg | Video/audio (needed from Step 2) | https://ffmpeg.org/download.html | `ffmpeg -version` |

On Windows, tick **"Add Python to PATH"** during the Python install. On Windows, FFmpeg is easiest with `winget install ffmpeg`; on Mac, `brew install ffmpeg`.

---

## Part 1: Get the project folder

Download and unzip the `dubber` folder, then open a terminal inside it.

- Windows: open the folder, click the address bar, type `cmd`, press Enter.
- Mac: right-click the folder, choose "New Terminal at Folder".

You should see `backend`, `worker`, `README.md` when you run `dir` (Windows) or `ls` (Mac).

---

## Part 2: Create the frontend

```
npx create-next-app@latest frontend --typescript --tailwind --eslint --app --src-dir --no-import-alias
```

Press Enter to accept any extra questions. Then:

```
cd frontend
npm run dev
```

**Check:** open http://localhost:3000. You should see the Next.js welcome page. Press `Ctrl+C` to stop it, then `cd ..` to go back.

---

## Part 3: Run the backend

```
cd backend
python -m venv .venv
```

Activate the virtual environment:

- Windows: `.venv\Scripts\activate`
- Mac/Linux: `source .venv/bin/activate`

You should now see `(.venv)` at the start of the line. Then:

```
pip install -r requirements.txt
uvicorn app.main:app --reload
```

**Check:** open http://localhost:8000/health. You should see `{"ok": true}`. Also try http://localhost:8000/docs for the automatic API page. Press `Ctrl+C` to stop.

---

## Part 4: Put it on GitHub

1. Create an empty repo on https://github.com/new (no README, no .gitignore).
2. In the `dubber` folder:

```
git init
git add .
git commit -m "Step 1: project skeleton"
git branch -M main
git remote add origin https://github.com/YOUR-USERNAME/dubber.git
git push -u origin main
```

**Check:** refresh the GitHub page and you should see your files. The `.gitignore` keeps videos, audio and `.env` files out of the repo.

---

## Daily start (after setup)

Use two terminals:

1. `cd backend`, activate `.venv`, run `uvicorn app.main:app --reload`
2. `cd frontend`, run `npm run dev`

---

## Common problems

| Problem | Fix |
|---|---|
| `npx` / `node` not found | Reinstall Node.js, then open a **new** terminal |
| `python` not found (Windows) | Try `py` instead of `python`, or reinstall with "Add to PATH" ticked |
| `.venv\Scripts\activate` blocked on Windows PowerShell | Run `Set-ExecutionPolicy -Scope CurrentUser RemoteSigned`, or use `cmd` instead |
| Port 3000 or 8000 already in use | Stop the other program, or use `--port 8001` for uvicorn / `npm run dev -- -p 3001` |
| `git push` asks for a password | Use a GitHub Personal Access Token, or sign in with GitHub Desktop |
| Browser blocks the frontend calling the backend | Make sure the frontend address is in `allowed_origins` in `backend/app/config.py` |

When Part 2 to Part 4 all pass their checks, Step 1 is finished. Send **Step 2** next.
