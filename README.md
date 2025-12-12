## Voice Order Agent (FastAPI + frontend)

### Run the backend
1) Install deps (uv + lockfile): `uv sync`
2) Start the API: `uv run uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --lifespan off`
   - If port 8000 is blocked, pick another (e.g., 9000) and update the frontend `API_URL` if needed.
3) Quick check:  
   `curl -X POST http://127.0.0.1:8000/voice/chat -H "Content-Type: application/json" -d '{"user_text":"Where is my order ORD123?"}'`
4) Interactive docs: http://127.0.0.1:8000/docs

### Run the frontend
1) From `frontend/`: `python -m http.server 3000` (or open `index.html` directly; the server avoids CORS quirks).
2) Visit http://127.0.0.1:3000 and use the UI. It calls `http://127.0.0.1:8000/voice/chat` by default.

### Environment
- Optional LLM key: set `GROQ_API_KEY=<your_key>` in `backend/.env` (and `GROQ_MODEL` if you want a different model). Demo replies from mock orders work without the key.
