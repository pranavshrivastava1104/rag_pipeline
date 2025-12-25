# Flask Frontend UI (for RAG Backend)

This is a multi-page Flask web UI that communicates with the FastAPI RAG backend via REST.

## What you get
- Upload page (PDF/DOCX) → calls backend `POST /api/documents/upload`
- Documents list page → calls backend `GET /api/documents`
- Q&A page per document → calls backend `POST /api/qa`
- Summary page per document → calls backend `GET /api/summary/{document_id}`
- Conversations page (list + detail + delete) → calls backend `GET/DELETE /api/conversations...`

## Prerequisites
- Python 3.11+ (64-bit)
- The FastAPI backend running (default: `http://localhost:8000`)

## Run (Windows PowerShell)

### 1) Create & activate a virtualenv
```powershell
cd flask_frontend
python -m venv .venv
. .\.venv\Scripts\Activate.ps1
```

### 2) Install dependencies
```powershell
pip install -r requirements.txt
```

### 3) Configure backend URL (optional)
By default the frontend calls `http://localhost:8000`.

To change it:
```powershell
$env:BACKEND_BASE_URL = "http://localhost:8000"
```

### 4) Run the frontend
```powershell
python run.py
```

Open the UI:
- http://localhost:5000

## Run backend + frontend (typical)

**Terminal 1 (backend)**
```powershell
cd rag_project
. .\.venv\Scripts\Activate.ps1
uvicorn main:app --reload --port 8000
```

**Terminal 2 (frontend)**
```powershell
cd flask_frontend
. .\.venv\Scripts\Activate.ps1
python run.py
```

## Notes
- This UI stores the latest `conversation_id` per document in the browser session so follow-up questions stay in the same chat.
- For a new chat, use the “Start New Conversation” button on the Q&A page.
