# CampusAI — College Document Assistant

## Restored local run, 27 November 2026

The public frontend is at <https://campus-ai-dun.vercel.app>. Its
`NEXT_PUBLIC_API_URL` points to <https://campusai-8etn.onrender.com>.
Check `/api/health` on that backend when the site loads but login or chat fails.

The project is at `D:\Files\Projects\Web Apps\College Chatbot\Code`.
`D:\PROJECTS\College_Chatbot` is a Windows junction pointing to the same folder.

From PowerShell in the project folder, run:

```powershell
.\Start-CampusAI.ps1
```

Then open <http://127.0.0.1:3000>. The script starts the existing Python environment
and the built Next.js application in hidden processes. It checks the backend and
frontend URLs, and writes logs under `.local-run/`. It reuses occupied ports;
if another app is using a port, inspect it before stopping any process.
These processes need to be started again after restarting Windows.

If you edit the frontend, rebuild it with `npm --prefix client run build` before
restarting the frontend. For active development, use `npm --prefix client run dev`
in a terminal instead of running the built frontend on the same port.

### What was checked

- No services were listening on ports 3000 or 8000 at the initial check.
- The configured cloud PostgreSQL database connected successfully.
- The existing Gemini key authenticated; the configured generation and embedding
  models were listed by the provider.
- The active database contained five READY documents and 24 searchable chunks;
  all five original files were available locally.
- All 10 existing backend tests passed against the configured services, including
  a generated answer with a calendar citation. The frontend production build passed.
  A separate TypeScript check (`tsc --noEmit --project client/tsconfig.json`) also passed.
- A temporary document was uploaded through the running API, embedded, and marked
  READY. The temporary document and its uploaded file were removed after the check.
- Both local HTTP services responded successfully. Some generated answers took
  roughly 16-41 seconds during verification, so a running server does not mean
  every answer will be instant.
- The existing pipeline verification script passed all 29 checks, including
  exam/hostel/library questions, unknown-question handling, and streaming events.

### Architecture in plain words

There are two running applications. The Next.js/React frontend on port 3000 is
what you see. The FastAPI/Python backend on port 8000 does authentication,
document processing, searching, and answering. The frontend calls the backend
over HTTP. The backend connects to PostgreSQL for records and vectors, to Gemini
for embeddings and answers, and to the local `uploads/` folder for original files.

**Document upload, step by step:**

1. An administrator uploads a PDF, DOCX, TXT, or Markdown file.
2. The backend saves the file in `uploads/` and a document record in the database.
3. A background task extracts and cleans the text, preserving available page and
   section information. Scanned image-only PDFs need OCR, which is not implemented.
4. The chunker groups text by section and paragraph. Its 750-token target and
   100-token overlap are estimates based on four characters per token, not exact
   tokenizer counts or guaranteed hard limits.
5. Gemini converts each chunk into a 768-number embedding representing its meaning.
6. The text, metadata, and vector are saved in PostgreSQL with pgvector. The
   document is marked READY when processing finishes.

**A question, step by step:**

1. Login checks the password and returns a signed JWT access token. Student and
   administrator roles determine which API routes can be accessed.
2. The browser sends the question and token to `/api/chat`.
3. The backend stores the question and embeds it using the same embedding model.
4. Vector search compares it with chunks from READY documents, applies optional
   document filters, and selects up to eight matches with cosine similarity at
   least 0.20. This is similarity search, not MMR.
5. If no usable matches remain, a fixed "could not find" response is returned.
6. Otherwise the prompt contains the retrieved passages, source numbers, question,
   recent conversation, and instructions to answer only from the supplied text.
7. Gemini writes the answer. The browser receives text incrementally through
   Server-Sent Events (SSE). Source cards display the retrieved excerpts.
8. The backend saves the answer, source references, and retrieval diagnostics so
   conversation history and administrator analytics can be displayed later.

### Where each part lives

| Responsibility | File or folder |
| --- | --- |
| Screens and chat interface | `client/app/`, `client/components/chat/` |
| Browser API calls and token storage | `client/lib/api.ts`, `client/lib/auth.tsx` |
| Backend startup and API registration | `server/app/main.py` |
| Passwords and signed tokens | `server/app/services/auth_service.py` |
| Upload processing | `server/app/services/ingestion_service.py` |
| Extraction, chunking, embeddings | `server/app/rag/` |
| Vector search | `server/app/repositories/chunk_repository.py` |
| Prompt and citation numbering | `server/app/rag/prompting/prompter.py` |
| Answer orchestration and streaming | `server/app/services/chat_service.py` |
| Database tables | `server/app/models/` |

### Configuration and important limits

The backend reads the root `.env`. It currently uses cloud PostgreSQL and Gemini;
the SQLite file on disk is a separate local database, not the active one.
The frontend reads `client/.env.local` when present; otherwise it calls
`http://localhost:8000`. Public deployments need their own backend API URL configured
when building the frontend. Original uploads are local, so the database alone does
not preserve the complete project. Back up original files as well.

The current five documents are seeded examples about calendar dates, hostel,
fees, placements, and library rules. They are not independently verified college
policies. Use them to learn and demonstrate the pipeline; upload authentic college
documents before relying on answers. The model is not trained on uploads: the
system retrieves passages and supplies them at answer time.

Citations are retrieved sources, not an automated proof that every answer claim
is correct. Prompt rules and a similarity threshold reduce unsupported answers but
cannot guarantee zero hallucinations. `FINAL_CONTEXT_CHUNKS=5` is declared in
configuration but the current retrieval code does not enforce it. When no API key
is configured, the code has a basic offline vectorizer and extractive answer mode;
that is not equivalent to Gemini semantic search. Changing embedding models requires
re-embedding existing documents consistently.

The older Python 3.9 environment and deprecated `google.generativeai` SDK still
worked during this check. Updating them is future maintenance. This restoration
does not confirm the status of any earlier Vercel or Render deployment.

### What the repository history confirms

Git records an initial commit and the main assistant implementation on 30 August
2026. On 31 August, follow-up changes addressed Vercel project setup, Render startup
and Python configuration, and missing frontend API/auth files. This establishes
the recorded sequence; the repository does not contain a detailed history of every
design decision or an earlier teaching conversation.

### A first manual walkthrough

1. Open the app and use Student Demo on the login screen.
2. Ask: "When are the final semester end examinations?"
3. Read the answer, then click a source and compare its excerpt with the answer.
4. Ask about a policy that is absent from the examples and check the response.
5. Sign in with Admin Demo to inspect the five documents and their text chunks.
6. Open <http://localhost:8000/docs> to see the backend endpoints that the interface calls.

---

CampusAI is a full-stack college information assistant powered by **Retrieval-Augmented Generation (RAG)**. It retrieves text from uploaded documents (PDF, DOCX, TXT, MD), asks a language model to answer from that context, and displays the retrieved sources. Answers still need verification against the underlying documents.

---

## 🌟 Core Features

- **Strictly Grounded RAG Pipeline**: Ingests official college documents, normalizes text, creates semantic 750-token chunks, generates vector embeddings, stores them in PostgreSQL with `pgvector`, and searches by cosine similarity.
- **Traceable Citations & Sources**: Every generated claim maps directly to source cards showing Document Title, Page number, Section, and Vector Match Score.
- **Safe Unknown-Question Fallback**: Automatically rejects out-of-domain questions or below-threshold queries without guessing or inventing policies.
- **Real-Time Streaming Responses**: Powered by Server-Sent Events (SSE) emitting pipeline stages (`retrieval_started`, `retrieval_completed`, `token`, `sources`).
- **Role-Based Access Control (RBAC)**: Dedicated permissions for Students (querying, history, feedback) and Administrators (document ingestion, version management, analytics).
- **Executive AI Observability**: Admin dashboard with live metrics: Active Documents, Vector Chunks, Total Queries, Unknown Question Rate %, Average Latency, and User Satisfaction Meter.
- **Futuristic UI/UX**: Built with Next.js 14+ App Router, Tailwind CSS, dark glassmorphism, responsive animated layouts, and intuitive micro-interactions.

---

## 🏗️ Architecture

```
                               Browser Client
                            (Next.js 14+ / React)
                                      │
                                      ▼ HTTP / SSE
                       FastAPI Server (Python 3.9+)
            ┌─────────────────────────┴─────────────────────────┐
            ▼                                                   ▼
PostgreSQL + pgvector                                  LLM & Embeddings
(Relational Tables + Vectors)                      (Google Gemini / OpenAI)
```

---

## 🚀 Quick Start (Under 2 Minutes)

### 1. Backend Setup
```bash
# Activate virtual environment:
.\.venv\Scripts\Activate.ps1

# Seed admin, student, and demo documents:
python scripts/seed_admin.py
python scripts/seed_demo_data.py

# Start FastAPI server:
python -m uvicorn server.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Docs: `http://localhost:8000/docs`
- Health Endpoint: `http://localhost:8000/api/health`

### 2. Frontend Setup
In a new terminal:
```bash
cd client
npm run dev
```
Open **`http://localhost:3000`** in your browser!

### 3. Demo Credentials
- **Student Demo:** `student@campusai.edu` / `Student@123456`
- **Admin Demo:** `admin@campusai.edu` / `Admin@123456`
*(Or use the 1-Click Fast Demo buttons on the `/login` page)*

---

## 📁 Repository Structure

```text
campus-ai/
├── client/                      # Next.js 14+ Frontend
│   ├── app/                     # App Router pages (/chat, /admin, /documents, /login, /profile)
│   ├── components/              # Navbar, ChatSidebar, MessageItem, SourceModal, ChatComposer
│   ├── lib/                     # API client, Auth Context
│   └── Dockerfile
├── server/                      # FastAPI Backend
│   ├── app/
│   │   ├── api/                 # API Routes (/auth, /chat, /conversations, /documents, /admin)
│   │   ├── models/              # SQLAlchemy Models (User, Document, Chunk, Message, Feedback)
│   │   ├── schemas/             # Pydantic Schemas
│   │   ├── repositories/        # Database & Vector Repositories
│   │   ├── rag/                 # RAG Engine: Parsers, Chunker, Embeddings, Retriever, Prompter
│   │   ├── services/            # Ingestion, Chat, Auth, Storage, LLM Services
│   │   └── main.py              # Application Entrypoint
│   ├── tests/                   # Pytest Automated Test Suite
│   ├── requirements.txt
│   └── Dockerfile
├── scripts/
│   ├── seed_admin.py            # Creates default admin and student
│   └── seed_demo_data.py        # Indexes 5 official college documents
├── docker-compose.yml           # PostgreSQL + pgvector + Server + Client
├── .env.example                 # Master environment variable template
├── deploy.md                    # Detailed deployment & API keys guide
└── README.md
```

---

## 📖 Deployment Documentation
See [`deploy.md`](deploy.md) for full instructions on setting up cloud PostgreSQL with `pgvector` on Neon.tech, generating Google Gemini API keys, and deploying to Vercel and Render.
