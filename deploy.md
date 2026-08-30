# CampusAI Deployment & Configuration Guide (`deploy.md`)

This guide provides everything you need to run, configure, and deploy the **CampusAI RAG College Chatbot** end-to-end, including all required URLs, environment variables, API keys, zero-setup local instructions, Docker Compose setup, and cloud deployment guides.

---

## 1. Environment Variables & Keys Master Reference

CampusAI reads configuration from the root `.env` file for the backend and `client/.env.local` for the frontend.

### Complete `.env` Template:

```env
# ==========================================
# 1. APPLICATION SETTINGS
# ==========================================
APP_ENV=development
APP_NAME=CampusAI
CLIENT_URL=http://localhost:3000

# ==========================================
# 2. SECURITY & JWT AUTHENTICATION
# ==========================================
# Secret key used for signing JWT access tokens (must be at least 32 characters)
JWT_SECRET=super_secret_jwt_key_at_least_32_characters_long_for_security_production
JWT_EXPIRY_MINUTES=1440
PASSWORD_HASH_ROUNDS=12

# ==========================================
# 3. DATABASE & VECTOR STORAGE
# ==========================================
# OPTION A (Zero-Setup Local Dev / Offline Testing):
DATABASE_URL=sqlite:///./campus_ai.db

# OPTION B (PostgreSQL with pgvector - Production / Neon / Supabase):
# DATABASE_URL=postgresql://<user>:<password>@<neon-host>.aws.neon.tech/campus_ai?sslmode=require

# ==========================================
# 4. VECTOR RETRIEVAL SETTINGS
# ==========================================
VECTOR_DIMENSIONS=768
TOP_K=8
FINAL_CONTEXT_CHUNKS=5
SIMILARITY_THRESHOLD=0.20

# ==========================================
# 5. AI PROVIDER (Google Gemini or OpenAI)
# ==========================================
# Providers: "gemini" | "openai"
LLM_PROVIDER=gemini
LLM_MODEL=gemini-2.0-flash
EMBEDDING_PROVIDER=gemini
EMBEDDING_MODEL=text-embedding-004

# Enter your Google Gemini or OpenAI API Key:
LLM_API_KEY=
EMBEDDING_API_KEY=

# Note: If no API key is entered, CampusAI automatically activates its built-in
# offline fallback RAG vectorizer and extractive synthesis engine so you can test immediately!

# ==========================================
# 6. STORAGE & LIMITS
# ==========================================
STORAGE_PROVIDER=local
STORAGE_BUCKET=uploads
MAX_UPLOAD_SIZE_MB=25
```

---

## 2. Where & How to Get Required Keys (Free Tiers)

### A. Google Gemini API Key (Recommended & Free)
1. Visit **Google AI Studio**: [https://aistudio.google.com/](https://aistudio.google.com/)
2. Sign in with your Google account.
3. Click **"Get API key"** in the top navigation.
4. Click **"Create API key in new project"**.
5. Copy your key and paste it into `.env`:
   ```env
   LLM_PROVIDER=gemini
   LLM_MODEL=gemini-2.0-flash
   EMBEDDING_PROVIDER=gemini
   EMBEDDING_MODEL=text-embedding-004
   LLM_API_KEY=AIzaSy...your_gemini_key_here
   EMBEDDING_API_KEY=AIzaSy...your_gemini_key_here
   ```

### B. Free Cloud PostgreSQL with `pgvector` (Neon.tech)
1. Sign up for a free account at **[https://neon.tech/](https://neon.tech/)** (free tier includes 0.5 GiB storage and native pgvector).
2. Create a new project named `campusai`.
3. In the Neon Console, go to **SQL Editor** and run:
   ```sql
   CREATE EXTENSION IF NOT EXISTS vector;
   ```
4. In the Dashboard, copy the connection string (with **Connection pooling** checked or direct).
5. Paste it into your `.env`:
   ```env
   DATABASE_URL=postgresql://alex_owner:npg_xyz123@ep-cool-base-a21.us-east-2.aws.neon.tech/campus_ai?sslmode=require
   ```

### C. JWT Secret Generation
To generate a cryptographically strong 32-character secret:
- In PowerShell / Terminal:
  ```bash
  python -c "import secrets; print(secrets.token_hex(32))"
  ```
- Copy the resulting string and paste into `JWT_SECRET=...`

---

## 3. Step-by-Step Execution Guide

### Method 1: Instant Local Run (Fastest — Zero Setup)

#### Step 1: Initialize the Python Environment
Open a terminal in the project root (`d:\PROJECTS\College_Chatbot`):
```bash
# If .venv is not yet created:
python -m venv .venv

# Activate environment (Windows PowerShell):
.\.venv\Scripts\Activate.ps1

# Install requirements:
pip install -r server/requirements.txt
```

#### Step 2: Seed the Default Users and Official Documents
Run the seeder scripts to automatically create demo users, parse documents, generate embeddings, and index chunks:
```bash
python scripts/seed_admin.py
python scripts/seed_demo_data.py
```

> **Default Demo Accounts Created:**
> - **Student:** `student@campusai.edu` / `Student@123456`
> - **Admin:** `admin@campusai.edu` / `Admin@123456`

#### Step 3: Launch the FastAPI Backend
```bash
python -m uvicorn server.app.main:app --host 127.0.0.1 --port 8000 --reload
```
- API Health Check: `http://localhost:8000/api/health`
- Interactive OpenAPI Docs: `http://localhost:8000/docs`

#### Step 4: Launch the Next.js Frontend
In a separate terminal window:
```bash
cd client
npm run dev
```
Open your browser at: **`http://localhost:3000`**

---

### Method 2: Local Docker Compose (Full PostgreSQL + pgvector)

If you have Docker installed, you can launch the complete production-grade architecture in one command:

```bash
docker-compose up --build
```

Services started:
- **`postgres`**: PostgreSQL 16 with `pgvector` on port `5432`
- **`server`**: FastAPI backend on port `8000`
- **`client`**: Next.js frontend on port `3000`

To seed the docker database, run inside the server container:
```bash
docker exec -it campusai-server python scripts/seed_admin.py
docker exec -it campusai-server python scripts/seed_demo_data.py
```

---

### Method 3: Cloud Production Deployment

#### 1. Database Deployment (Neon.tech or Supabase)
- Create PostgreSQL instance on Neon.tech or Supabase.
- Enable `CREATE EXTENSION IF NOT EXISTS vector;`.
- Copy your `DATABASE_URL`.

#### 2. Backend Deployment (Render)
**Option A: 1-Click Blueprint (Recommended)**
1. On **[Render Dashboard](https://dashboard.render.com/)**, click **New +** -> **Blueprint**.
2. Connect your GitHub `CampusAI` repository.
3. Render reads `render.yaml` automatically.
4. Fill in the required environment secrets (`DATABASE_URL`, `LLM_API_KEY`, `EMBEDDING_API_KEY`, `CLIENT_URL`).
5. Click **Apply**.

**Option B: Manual Web Service**
1. Click **New +** -> **Web Service**.
2. Connect your GitHub `CampusAI` repository.
3. Settings:
   - **Environment**: `Python`
   - **Root Directory**: *(Leave empty / project root)*
   - **Build Command**: `pip install -r server/requirements.txt`
   - **Start Command**: `uvicorn server.app.main:app --host 0.0.0.0 --port $PORT`
   - **Health Check Path**: `/api/health`
4. Set Environment Variables:
   - `DATABASE_URL` = your Neon PostgreSQL connection string (with `?sslmode=require`)
   - `JWT_SECRET` = your 32+ character secret
   - `LLM_PROVIDER` = `gemini`
   - `LLM_MODEL` = `gemini-3.6-flash`
   - `EMBEDDING_PROVIDER` = `gemini`
   - `EMBEDDING_MODEL` = `gemini-embedding-001`
   - `VECTOR_DIMENSIONS` = `768`
   - `LLM_API_KEY` = your Google Gemini API key
   - `EMBEDDING_API_KEY` = your Google Gemini API key
   - `CLIENT_URL` = your deployed Vercel frontend URL or `*`

#### 3. Frontend Deployment (Vercel)
- Connect repository on **[Vercel](https://vercel.com/)**.
- Root Directory: `client`
- Framework Preset: `Next.js`
- Set Environment Variables:
  - `NEXT_PUBLIC_API_URL` = your deployed FastAPI backend URL (e.g. `https://campusai-backend.onrender.com`)
- Click **Deploy**!

---

## 4. Testing & Verification

### Running Automated Test Suites:
Run all backend unit and integration tests:
```bash
.venv/Scripts/python -m pytest server/tests/ -v
```

### Testing the RAG Pipeline:
1. **Log in as Student** (`student@campusai.edu` / `Student@123456` or click "Student Demo" on the login page).
2. Go to **`/chat`**.
3. Ask:
   > *"When are the final semester end examinations?"*
   - Verify that CampusAI streams the answer citing **[1] Academic Calendar 2026-27 (Fall Semester)**.
   - Click the source badge to inspect the exact excerpt and relevance score.
4. Ask an unknown question:
   > *"Can students keep pet turtles in the classroom?"*
   - Verify that CampusAI safely refuses to guess and triggers the unknown question fallback without hallucinating!
5. **Log in as Admin** (`admin@campusai.edu` / `Admin@123456`).
6. Navigate to **`/documents`** to upload new college notices or view chunk distributions.
7. Navigate to **`/admin`** to view live retrieval diagnostics and feedback metrics.
