# RAG-based Document Q&A System (Session 7 Assignment)

This project implements an end-to-end Retrieval-Augmented Generation (RAG) pipeline to do **Q&A** and **summarization** over uploaded **PDF/DOCX** documents using:

# RAG Document Q&A System (FastAPI + Flask UI + Chroma + SQLite + Ollama)

A full **Retrieval-Augmented Generation (RAG)** application that lets users **upload PDF/DOCX documents**, automatically **ingest & index** them into a vector store, and then perform **document-grounded Q&A**, **summarization**, and **conversation history management** through a clean Flask UI and FastAPI backend.

![Python](https://img.shields.io/badge/Python-3.11+-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![Flask](https://img.shields.io/badge/Flask-Frontend-black)
![ChromaDB](https://img.shields.io/badge/ChromaDB-Vector%20DB-orange)
![SQLite](https://img.shields.io/badge/SQLite-Metadata%20%26%20History-lightgrey)
![Ollama](https://img.shields.io/badge/Ollama-Local%20LLM-purple)

---

## Table of Contents
- [Features](#features)
- [Screenshots](#screenshots)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Getting Started (Quick Start)](#getting-started-quick-start)
  - [Prerequisites](#prerequisites)
  - [Backend Setup (FastAPI)](#backend-setup-fastapi)
  - [Frontend Setup (Flask UI)](#frontend-setup-flask-ui)
  - [Run Ollama (Local LLM)](#run-ollama-local-llm)
- [Usage](#usage)
  - [Upload & Ingest Documents](#upload--ingest-documents)
  - [Ask Questions (RAG)](#ask-questions-rag)
  - [Generate Summary](#generate-summary)
  - [Conversation History](#conversation-history)
- [Data Storage](#data-storage)
- [API Reference](#api-reference)
- [Deployment (Strategy 1: Single VM + Docker Compose)](#deployment-strategy-1-single-vm--docker-compose)
- [Contributing](#contributing)
- [License](#license)

---

## Features
- **Upload PDF/DOCX** and ingest into a RAG pipeline
- **Automatic chunking + embeddings** + indexing into **ChromaDB**
- **Grounded Q&A** (retrieves top chunks and answers using context)
- **Document summarization**
- **Conversation history** (per-document conversations, delete/manage)
- **Swagger API docs** for testing backend endpoints
- Optional: **Local LLM via Ollama** (no paid API required)

---

## Screenshots

### Frontend (Flask UI)
> Place these images under: `docs/screenshots/`

**1) Upload & Ingest**
![Upload Screen](docs/screenshots/01-upload.png)

**2) Documents List**
![Documents Screen](docs/screenshots/02-documents.png)

**3) Q&A Chat View**
![QA Screen](docs/screenshots/03-qa.png)

**4) Summary View**
![Summary Screen](docs/screenshots/04-summary.png)

**5) Conversations Management**
![Conversations Screen](docs/screenshots/05-conversations.png)

---

### Backend (FastAPI Swagger)
**6) Swagger Home**
![Swagger Home](docs/screenshots/06-swagger-home.png)

**7) Upload Endpoint**
![Swagger Upload](docs/screenshots/07-swagger-upload.png)

**8) Summary Endpoint**
![Swagger Summary](docs/screenshots/08-swagger-summary.png)

---

## Tech Stack
- **Backend:** FastAPI, Uvicorn
- **Frontend:** Flask + Bootstrap 5
- **Vector DB:** ChromaDB (persistent local storage)
- **Metadata / History DB:** SQLite (via SQLAlchemy)
- **Embeddings:** SentenceTransformers (local CPU embeddings)
- **LLM (optional):** Ollama (local model like `llama3.2:3b`)
- **File parsing:** PyMuPDF (PDF), python-docx (DOCX)

---

## Project Structure
A simplified overview:

rag_project/
├─ __pycache__/
├─ .venv/
├─ api/
├─ db/
├─ docs/
│  └─ screenshots/
├─ flask_frontend/
├─ services/
├─ utils/
├─ config.py
├─ main.py
├─ README.md
└─ requirements.txt


## Run Backend (FastAPI) — All Commands

```powershell
# 1) Go to backend folder
cd rag_project

# 2) Create virtual environment
py -3.11 -m venv .venv

# 3) Activate virtual environment (PowerShell)
. .\.venv\Scripts\Activate.ps1

# 4) Upgrade pip tools (recommended)
python -m pip install -U pip wheel setuptools

# 5) Install dependencies
pip install -r requirements.txt

# 6) (Optional) Enable Ollama local LLM
#    Make sure Ollama is installed and running on http://localhost:11434
#    ollama pull llama3.2:3b
$env:RAG_LLM_PROVIDER="ollama"
$env:RAG_OLLAMA_HOST="http://localhost:11434"
$env:RAG_OLLAMA_MODEL="llama3.2:3b"

# 7) Run backend server
uvicorn main:app --reload --host 0.0.0.0 --port 8000


# 1) Go to frontend folder
cd rag_project\flask_frontend

# 2) Create virtual environment
py -3.11 -m venv .venv

# 3) Activate virtual environment (PowerShell)
. .\.venv\Scripts\Activate.ps1

# 4) Upgrade pip (recommended)
python -m pip install -U pip wheel setuptools

# 5) Install dependencies
pip install -r requirements.txt

# 6) Configure backend URL + timeout (recommended for large PDFs)
$env:BACKEND_BASE_URL="http://localhost:8000"
$env:BACKEND_TIMEOUT="600"

# 7) Run frontend server
python run.py
