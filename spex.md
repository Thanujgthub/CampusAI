# Spec Driven Development
# Building a Production-Ready RAG-Based College Chatbot
## (CampusAI) with SDD

---

## Table of Contents

1. Introduction
2. What Spec Driven Development Means
3. Project Goal
4. Product Definition
5. Target Users and Roles
6. Functional Requirements
7. RAG Architecture
8. Approved Tech Stack
9. Authentication and Authorization
10. Document Management
11. Document Processing Pipeline
12. Embedding and Vector Search
13. Retrieval and Re-Ranking
14. RAG Answer Generation
15. Unknown Question Handling
16. Conversation and Chat History
17. Source and Citation System
18. Admin Dashboard
19. Frontend Pages
20. Backend Architecture
21. Database Schema
22. Vector Database Schema
23. API Contract
24. API Error Model
25. WebSocket / Streaming Contract
26. Folder Structure
27. Environment Variables
28. Security Requirements
29. RAG Quality Requirements
30. Performance Requirements
31. Logging, Monitoring, and Observability
32. Testing Requirements
33. Deployment Architecture
34. Development Phases
35. Definition of Done
36. Final Acceptance Criteria
37. Codex / AI Coding Agent Instructions
38. Common Failure Modes to Avoid
39. Final Expected Outcome

---

# 1. Introduction

This document is the single source of truth for building a full-stack AI-powered college information assistant called **CampusAI**.

CampusAI must answer student questions using a controlled college knowledge base containing documents such as:

- Admissions information
- Department information
- Course details
- Fee structures
- Exam rules
- Academic calendars
- Hostel rules
- Library information
- Clubs and activities
- Placement information
- Scholarships
- College policies
- Official notices
- Event announcements
- Frequently asked questions
- Uploaded PDF, DOCX, TXT, and other supported documents

The defining feature of this project is **Retrieval-Augmented Generation (RAG)**.

A normal LLM chatbot is not sufficient.

The application must implement the complete retrieval pipeline:

> **Document → Extraction → Cleaning → Chunking → Metadata → Embedding → Vector Database → Similarity Search → Optional Re-Ranking → Context Construction → LLM → Answer + Sources**

The chatbot must answer from retrieved college information and must explicitly say when the knowledge base does not contain enough relevant information.

The application must support student authentication, document upload, document processing, semantic search, conversational context, source references, administrative document management, persistent storage, and deployment.

---

# 2. What Spec Driven Development Means

Spec Driven Development, or SDD, means the product specification is defined before implementation.

The specification must determine:

- What the application does
- Who can use it
- What technologies are allowed
- Which pages must exist
- Which backend modules must exist
- Which API endpoints are required
- Which database collections/tables are required
- How the RAG pipeline works
- How documents are processed
- How citations are generated
- How unknown questions are handled
- How authentication works
- How errors are handled
- How the system is tested
- How the application is deployed
- What conditions define completion

The AI coding agent must treat this document as the authoritative contract.

When implementation details are ambiguous, the agent must choose the smallest implementation that satisfies the specification and must not silently remove a required feature.

---

# 3. Project Goal

Build a working college information assistant that allows:

1. A student to sign up or log in.
2. A student to ask a college-related question.
3. The system to convert the query into an embedding.
4. The system to search the vector database for relevant document chunks.
5. The system to optionally re-rank the retrieved chunks.
6. The system to build a context package from the best chunks.
7. The LLM to generate an answer strictly grounded in that context.
8. The UI to show the answer and its source documents.
9. The system to refuse or qualify the answer when sufficient evidence is unavailable.
10. An administrator to upload, process, update, deactivate, and delete documents.
11. The system to retain chat history and conversation context.
12. The deployed application to function end-to-end.

The application is complete only when the real retrieval path is working.

---

# 4. Product Definition

## 4.1 Product Name

**CampusAI**

## 4.2 Product Type

Full-stack Retrieval-Augmented Generation college chatbot.

## 4.3 Primary User

Student searching for official college information.

## 4.4 Secondary User

Administrator responsible for maintaining the knowledge base.

## 4.5 Primary User Flow

```text
Login
  ↓
Open Chat
  ↓
Ask Question
  ↓
Create Query Embedding
  ↓
Search Vector Database
  ↓
Retrieve Top-K Chunks
  ↓
Re-Rank Relevant Chunks
  ↓
Apply Similarity / Relevance Threshold
  ↓
Build Grounded Context
  ↓
LLM Generation
  ↓
Validate / Format Answer
  ↓
Display Answer + Sources
  ↓
Persist Conversation
```

## 4.6 Admin Flow

```text
Admin Login
  ↓
Open Admin Dashboard
  ↓
Upload Document
  ↓
Validate File
  ↓
Extract Text
  ↓
Clean Text
  ↓
Chunk Text
  ↓
Generate Embeddings
  ↓
Store Chunks + Metadata
  ↓
Store Vectors
  ↓
Mark Document READY
  ↓
Document Becomes Searchable
```

---

# 5. Target Users and Roles

## 5.1 Student

Students must be able to:

- Register
- Log in
- Log out
- View profile
- Start conversations
- Ask questions
- Continue previous conversations
- View citations
- Open source metadata
- Give answer feedback
- Delete their own conversations
- Search their own chat history

Students must not be able to:

- Upload official knowledge-base documents
- Delete knowledge-base documents
- Modify document metadata belonging to the institution
- Access another student's conversations
- Access admin-only analytics
- Access internal system prompts

## 5.2 Admin

Admins must be able to:

- Log in
- Upload documents
- View document processing status
- Retry failed document processing
- Activate/deactivate documents
- Replace document versions
- Delete documents
- Search and filter documents
- View chunk counts
- View document metadata
- View processing errors
- View basic chatbot usage analytics
- Review user feedback
- View retrieval diagnostics for supported admin views

---

# 6. Functional Requirements

## 6.1 Authentication

The application must support:

- Email + password registration
- Email + password login
- JWT-based authentication
- Protected routes
- `/api/auth/me`
- Logout
- Role-based access
- Password hashing
- Session persistence
- Unauthorized request handling

## 6.2 Chat

The chatbot must support:

- New conversation
- Send message
- Receive answer
- Streaming answer display
- Conversation context
- Source references
- Loading state
- Error state
- Unknown-question state
- Retry generation
- Feedback
- Conversation history
- Conversation deletion

## 6.3 Documents

Supported initial file types:

- PDF
- DOCX
- TXT
- Markdown

Optional future formats:

- HTML
- CSV
- Scanned PDFs through OCR

Each document must have:

- File name
- Display title
- Document type
- Department
- Category
- Version
- Status
- Upload timestamp
- Uploaded by
- Processing timestamp
- Chunk count
- File size
- Content hash
- Active/inactive state

## 6.4 Search

The search layer must support:

- Semantic similarity search
- Top-K retrieval
- Metadata filtering
- Similarity threshold
- Optional keyword / lexical search
- Optional re-ranking
- Result deduplication
- Source grouping

## 6.5 Source Display

Every grounded answer should expose the sources that contributed to it.

A source item should display:

- Document title
- Document type
- Section / page where available
- Relevant excerpt
- Source identifier
- Relevance score when configured for display

---

# 7. RAG Architecture

The RAG pipeline is mandatory.

## 7.1 Ingestion Pipeline

```text
Upload
  ↓
File Validation
  ↓
Text Extraction
  ↓
Text Normalization
  ↓
Section / Page Detection
  ↓
Chunking
  ↓
Metadata Attachment
  ↓
Embedding Generation
  ↓
Vector Storage
  ↓
Relational Document + Chunk Storage
  ↓
Document READY
```

## 7.2 Query Pipeline

```text
User Question
  ↓
Query Validation
  ↓
Conversation Context Selection
  ↓
Query Embedding
  ↓
Vector Search
  ↓
Metadata Filtering
  ↓
Top-K Candidates
  ↓
Optional Re-Ranking
  ↓
Threshold Filtering
  ↓
Context Packing
  ↓
Prompt Construction
  ↓
LLM
  ↓
Grounding / Citation Validation
  ↓
Final Answer
  ↓
Sources
  ↓
Persist Message
```

## 7.3 Mandatory Principle

The LLM must not be treated as the primary knowledge source for college-specific facts.

For college questions, generated responses must be grounded in retrieved knowledge-base content whenever suitable content exists.

The prompt must explicitly instruct the LLM:

> Use only the supplied college context for factual college-specific claims. Do not invent policies, fees, dates, rules, contact details, deadlines, or requirements. When the supplied context is insufficient, say that the information was not found in the available college knowledge base.

---

# 8. Approved Tech Stack

The following stack is the baseline implementation.

## 8.1 Frontend

- Next.js
- React
- TypeScript
- Tailwind CSS
- TanStack Query
- React Hook Form
- Zod
- Lucide React
- Markdown renderer
- Browser EventSource or fetch streaming for streamed responses

## 8.2 Backend

- Python
- FastAPI
- Pydantic
- SQLAlchemy
- Alembic
- JWT authentication
- Argon2 or bcrypt password hashing
- Uvicorn

## 8.3 RAG / AI Layer

- LangChain components may be used where useful
- LangGraph is optional and must not be introduced only for appearance
- Embedding provider must be abstracted behind an `EmbeddingService`
- LLM provider must be abstracted behind an `LLMService`
- Vector search must be implemented through a dedicated repository/service
- The application must support a configurable embedding model
- The application must support a configurable chat model

## 8.4 Database

Primary database:

- PostgreSQL

Vector storage:

- pgvector extension inside PostgreSQL

This project should prefer PostgreSQL + pgvector for the first production version so relational records and vector data remain easy to manage and back up together.

## 8.5 File Storage

Storage abstraction:

- Local filesystem for development
- S3-compatible object storage for production

The storage implementation must be hidden behind a `FileStorageService`.

## 8.6 Optional Infrastructure

- Redis for caching and background jobs
- Celery / RQ / FastAPI background tasks depending on deployment complexity
- Docker
- Docker Compose

The application must still be understandable and runnable in a local development environment without unnecessary infrastructure.

---

# 9. Authentication and Authorization

## 9.1 Registration

`POST /api/auth/register`

Required fields:

- name
- email
- password

Validation:

- Email must be valid
- Password must satisfy the configured minimum length
- Email must be unique
- Password must never be stored in plain text

## 9.2 Login

`POST /api/auth/login`

Returns:

- access token
- user profile
- role

## 9.3 JWT

JWT must include:

- user id
- role
- issued-at
- expiry

The backend must validate every protected request.

## 9.4 Roles

```text
student
admin
```

Role checks must be implemented in backend dependencies/middleware rather than only hidden in the frontend.

---

# 10. Document Management

## 10.1 Upload Requirements

The admin upload flow must:

1. Validate file extension
2. Validate MIME type
3. Validate file size
4. Calculate content hash
5. Create document record
6. Store original file
7. Start processing job
8. Update processing state
9. Store chunks
10. Generate embeddings
11. Insert vectors
12. Mark document as READY

## 10.2 Document States

Allowed values:

```text
UPLOADED
PROCESSING
READY
FAILED
ARCHIVED
DELETING
```

## 10.3 Duplicate Documents

Documents with the same content hash must not create duplicate indexed content unless the administrator explicitly creates a new version.

## 10.4 Document Versioning

A logical document can have multiple versions.

Example:

```text
Academic Calendar
  ├── v1
  ├── v2
  └── v3 (current)
```

Only the active version should participate in normal student retrieval unless an admin-specific query requests historical versions.

---

# 11. Document Processing Pipeline

## 11.1 Text Extraction

Each parser must output a common internal structure:

```text
ExtractedDocument
- document_id
- pages[]
- page_number
- text
- headings[]
- source_metadata
```

For PDF pages, page numbers must be preserved when available.

For DOCX, paragraph and heading information should be preserved where practical.

## 11.2 Text Cleaning

Cleaning must:

- Normalize whitespace
- Remove repeated empty lines
- Preserve meaningful headings
- Preserve list structure
- Preserve page boundaries
- Preserve dates
- Preserve numbers
- Preserve URLs
- Avoid destroying table meaning

## 11.3 Chunking

Chunking must be deterministic and configurable.

Suggested baseline:

- Target chunk size: 700–1,000 tokens
- Chunk overlap: 100–150 tokens

These values must live in configuration rather than being hard-coded throughout the codebase.

Chunking should prefer semantic boundaries such as:

1. heading
2. paragraph
3. list
4. table region
5. fallback fixed-size split

Each chunk must have:

- chunk id
- document id
- version id
- chunk index
- text
- page number if available
- section title if available
- token count
- metadata

---

# 12. Embedding and Vector Search

## 12.1 Embedding Service

Create an interface:

```text
EmbeddingService
- embed_documents(texts)
- embed_query(text)
- model_name()
- dimensions()
```

The rest of the application must not depend directly on one provider SDK.

## 12.2 Vector Database

Use PostgreSQL with pgvector.

Each chunk must contain an embedding vector.

The vector index must be configured according to the chosen pgvector strategy.

## 12.3 Search Parameters

Configuration must include:

- `TOP_K`
- `SIMILARITY_THRESHOLD`
- embedding model
- vector dimensions
- metadata filters

Example baseline:

```text
TOP_K = 8
FINAL_CONTEXT_CHUNKS = 5
SIMILARITY_THRESHOLD = configurable
```

These are starting defaults and must remain configurable.

## 12.4 Metadata Filters

The retrieval layer must support filters such as:

- department
- document category
- document type
- academic year
- active version
- document status

---

# 13. Retrieval and Re-Ranking

## 13.1 Baseline Retriever

The first implementation must support vector similarity search.

## 13.2 Optional Hybrid Search

The architecture should permit future hybrid retrieval:

```text
Vector Search
+
Keyword / BM25 Search
↓
Candidate Merge
↓
Deduplication
↓
Re-Ranking
```

This does not need to be implemented before MVP unless time permits.

## 13.3 Re-Ranking

A re-ranker may be added after baseline retrieval.

The architecture must isolate re-ranking in:

```text
RerankerService
```

The system must not require re-ranking for the first working version.

## 13.4 Retrieval Trace

For every answer generation request, the backend should be able to record:

- query text
- query embedding model
- retrieved chunk ids
- similarity scores
- final selected chunks
- retrieval latency
- LLM latency
- answer generation status

This information is intended primarily for diagnostics and admin evaluation.

---

# 14. RAG Answer Generation

## 14.1 Prompt Structure

The generation prompt must contain:

1. System instruction
2. Answering rules
3. User question
4. Relevant conversation context
5. Retrieved college context
6. Citation mapping instructions

## 14.2 Grounding Rules

The model must:

- Prefer exact information in retrieved context
- Use the newest active source when multiple current sources conflict
- Avoid inventing missing values
- Avoid inventing policy exceptions
- Avoid making unsupported claims
- Clearly communicate uncertainty
- Mention when information could not be found
- Cite the relevant source chunk(s)

## 14.3 Context Formatting

Retrieved chunks should be passed with explicit source identifiers.

Example:

```text
[Source 1]
Document: Academic Calendar 2026-27
Page: 3
Section: Examination Schedule
Content:
...

[Source 2]
Document: Hostel Handbook
Page: 11
Section: Visitor Rules
Content:
...
```

The model must be instructed to map factual claims to these source identifiers.

---

# 15. Unknown Question Handling

Unknown-question handling is a core feature.

The system must not confidently answer a question when retrieval fails.

## 15.1 Unknown Conditions

Return a grounded "not found" response when:

- No candidate passes the similarity threshold
- Retrieved content is empty
- Retrieved chunks are unrelated
- The document is not active
- The evidence does not contain the requested fact
- The model cannot support a factual response from supplied context

## 15.2 Example Behavior

User:

> What is the hostel fine for losing a room key?

If no relevant evidence exists, the chatbot should say that the information was not found in the available college knowledge base rather than inventing a fine.

## 15.3 Optional Follow-Up

The UI may suggest:

- Try another question
- Search a specific department
- Contact the relevant office

The system must not fabricate contact details unless they exist in the knowledge base.

---

# 16. Conversation and Chat History

## 16.1 Conversations

A conversation must have:

- id
- user id
- title
- created_at
- updated_at

## 16.2 Messages

Each message must contain:

- id
- conversation id
- role
- content
- created_at

Allowed roles:

```text
user
assistant
system
```

System messages should not be exposed to students.

## 16.3 Assistant Metadata

Assistant messages should optionally contain:

- source ids
- retrieval metadata
- response status
- latency
- model name
- feedback status

## 16.4 Context Window

The backend must not send the entire conversation to the LLM indefinitely.

Use a configurable strategy such as:

- latest N messages
- summary + recent messages

The context-building service must be isolated from the chat controller.

---

# 17. Source and Citation System

Sources are mandatory for grounded answers.

## 17.1 Source Object

Each returned source should contain:

```json
{
  "source_id": "src_123",
  "document_id": "doc_123",
  "document_title": "Academic Calendar 2026-27",
  "page": 3,
  "section": "Examination Schedule",
  "excerpt": "....",
  "relevance_score": 0.91
}
```

## 17.2 Source UI

Each source card should show:

- Title
- Page or section
- Short excerpt
- "Open source" action where supported

## 17.3 Citation Mapping

The backend should maintain a deterministic mapping:

```text
Answer citation [1] → Source object 1
Answer citation [2] → Source object 2
```

The UI must not try to reconstruct citation metadata from raw LLM text.

---

# 18. Admin Dashboard

The admin dashboard must contain:

## 18.1 Overview

Metrics:

- Total documents
- Active documents
- Processing documents
- Failed documents
- Total chunks
- Total conversations
- Total questions
- Unknown-answer rate
- Average retrieval latency
- Average response latency

## 18.2 Documents

Features:

- Upload
- Search
- Filter
- Sort
- View details
- Retry processing
- Activate
- Archive
- Delete
- Create new version

## 18.3 Processing Detail

For each document:

```text
Upload
→ Extraction
→ Chunking
→ Embedding
→ Vector Insert
→ READY
```

Failures must expose a useful error message for administrators.

## 18.4 Feedback

Admin should be able to review:

- Helpful / not helpful counts
- Recent negative feedback
- Questions associated with negative feedback
- Sources used by those answers

---

# 19. Frontend Pages

The application must provide the following pages.

## `/`

Landing page.

Must contain:

- Product explanation
- RAG explanation at a simple level
- Login CTA
- Register CTA

## `/login`

Authentication form.

## `/register`

Registration form.

## `/chat`

Main student chat page.

Must contain:

- Conversation sidebar
- Message list
- Chat composer
- Streaming response
- Sources panel/cards
- Feedback controls
- Empty state
- Error state

## `/chat/[conversationId]`

Specific conversation view.

## `/documents`

Admin-only document management page.

## `/documents/[id]`

Admin-only document detail page.

## `/admin`

Admin dashboard.

## `/profile`

User profile and account settings.

---

# 20. Backend Architecture

Use a layered architecture.

```text
API Routes
   ↓
Controllers
   ↓
Services
   ↓
Repositories
   ↓
Database / Vector Database
```

AI-specific flow:

```text
Chat Controller
   ↓
Chat Service
   ↓
Query Processing Service
   ↓
Embedding Service
   ↓
Retriever Service
   ↓
Reranker Service
   ↓
Context Builder
   ↓
LLM Service
   ↓
Citation / Grounding Validation
```

Document flow:

```text
Document Controller
   ↓
Document Service
   ↓
File Storage Service
   ↓
Parser Service
   ↓
Chunking Service
   ↓
Embedding Service
   ↓
Vector Repository
```

Controllers must remain thin.

Business logic must live in services.

Database queries must live in repositories.

Provider SDKs must be hidden behind interfaces.

---

# 21. Database Schema

PostgreSQL must contain at least the following logical tables.

## 21.1 Users

```text
users
- id UUID PK
- name
- email UNIQUE
- password_hash
- role
- is_active
- created_at
- updated_at
- last_login_at
```

## 21.2 Documents

```text
documents
- id UUID PK
- title
- original_filename
- mime_type
- file_size
- storage_key
- content_hash
- category
- department
- academic_year
- status
- current_version_id
- uploaded_by
- created_at
- updated_at
```

## 21.3 Document Versions

```text
document_versions
- id UUID PK
- document_id
- version_number
- storage_key
- content_hash
- extraction_status
- chunk_count
- created_by
- created_at
```

## 21.4 Document Chunks

```text
document_chunks
- id UUID PK
- document_id
- document_version_id
- chunk_index
- text
- page_number
- section_title
- token_count
- metadata JSONB
- embedding vector
- created_at
```

The embedding vector dimension must match the selected embedding model.

## 21.5 Conversations

```text
conversations
- id UUID PK
- user_id
- title
- created_at
- updated_at
```

## 21.6 Messages

```text
messages
- id UUID PK
- conversation_id
- role
- content
- model
- status
- created_at
```

## 21.7 Message Sources

```text
message_sources
- id UUID PK
- message_id
- chunk_id
- source_order
- relevance_score
- excerpt
- created_at
```

## 21.8 Feedback

```text
feedback
- id UUID PK
- message_id
- user_id
- rating
- comment
- created_at
```

Allowed rating:

```text
positive
negative
```

## 21.9 Retrieval Logs

```text
retrieval_logs
- id UUID PK
- message_id
- query
- top_k
- selected_count
- average_score
- latency_ms
- created_at
```

## 21.10 Audit Logs

```text
audit_logs
- id UUID PK
- actor_user_id
- action
- entity_type
- entity_id
- metadata JSONB
- created_at
```

---

# 22. Vector Database Schema

The application uses pgvector inside PostgreSQL.

Each indexed chunk must contain:

```text
chunk_id
document_id
document_version_id
embedding
department
category
academic_year
is_active
```

The vector repository must support:

```text
search(query_embedding, top_k, filters)
```

Return:

```text
chunk
score
document metadata
page
section
```

Vector records for archived document versions must not be returned by default.

---

# 23. API Contract

All APIs use:

```text
/api/...
```

## 23.1 Health

```text
GET /api/health
```

Returns service health.

## 23.2 Authentication

```text
POST /api/auth/register
POST /api/auth/login
POST /api/auth/logout
GET  /api/auth/me
```

## 23.3 Conversations

```text
GET    /api/conversations
POST   /api/conversations
GET    /api/conversations/:id
DELETE /api/conversations/:id
```

## 23.4 Messages / Chat

```text
POST /api/conversations/:id/messages
POST /api/chat
```

`POST /api/chat` should support streaming.

Request:

```json
{
  "conversation_id": "uuid",
  "message": "What are the exam registration dates?",
  "filters": {
    "department": null,
    "category": null,
    "academic_year": "2026-27"
  }
}
```

Response metadata must include:

- answer
- sources
- retrieval status
- conversation id
- message id

## 23.5 Feedback

```text
POST /api/messages/:id/feedback
DELETE /api/messages/:id/feedback
```

## 23.6 Documents

Admin-only:

```text
GET    /api/admin/documents
POST   /api/admin/documents
GET    /api/admin/documents/:id
POST   /api/admin/documents/:id/process
POST   /api/admin/documents/:id/activate
POST   /api/admin/documents/:id/archive
DELETE /api/admin/documents/:id
```

## 23.7 Admin Analytics

```text
GET /api/admin/analytics/overview
GET /api/admin/analytics/feedback
GET /api/admin/analytics/retrieval
```

---

# 24. API Error Model

All API errors must follow a consistent format.

Example:

```json
{
  "error": {
    "code": "DOCUMENT_NOT_FOUND",
    "message": "The requested document does not exist.",
    "request_id": "req_123"
  }
}
```

Known error codes should include:

```text
AUTH_REQUIRED
INVALID_CREDENTIALS
FORBIDDEN
VALIDATION_ERROR
DOCUMENT_NOT_FOUND
DOCUMENT_PROCESSING_FAILED
UNSUPPORTED_FILE_TYPE
FILE_TOO_LARGE
DUPLICATE_DOCUMENT
CONVERSATION_NOT_FOUND
RETRIEVAL_FAILED
NO_RELEVANT_CONTEXT
LLM_PROVIDER_ERROR
RATE_LIMITED
INTERNAL_ERROR
```

The backend must not expose stack traces to end users.

---

# 25. WebSocket / Streaming Contract

The chatbot should support streaming responses.

Preferred first implementation:

```text
HTTP streaming using fetch/EventSource-compatible transport
```

The server may emit events such as:

```text
retrieval_started
retrieval_completed
generation_started
token
sources
generation_completed
error
```

Example:

```json
{
  "type": "retrieval_completed",
  "data": {
    "source_count": 4
  }
}
```

The frontend must render a natural streaming experience without exposing internal prompt text or sensitive retrieval diagnostics.

---

# 26. Folder Structure

Recommended structure:

```text
campus-ai/
├── client/
│   ├── app/
│   │   ├── page.tsx
│   │   ├── login/
│   │   ├── register/
│   │   ├── chat/
│   │   ├── profile/
│   │   ├── admin/
│   │   └── documents/
│   ├── components/
│   │   ├── chat/
│   │   ├── sources/
│   │   ├── documents/
│   │   ├── admin/
│   │   ├── auth/
│   │   └── ui/
│   ├── lib/
│   ├── hooks/
│   ├── services/
│   ├── types/
│   └── middleware.ts
│
├── server/
│   ├── app/
│   │   ├── main.py
│   │   ├── config.py
│   │   ├── dependencies.py
│   │   ├── api/
│   │   │   ├── auth.py
│   │   │   ├── chat.py
│   │   │   ├── conversations.py
│   │   │   ├── documents.py
│   │   │   └── admin.py
│   │   ├── controllers/
│   │   ├── services/
│   │   │   ├── auth_service.py
│   │   │   ├── chat_service.py
│   │   │   ├── retrieval_service.py
│   │   │   ├── embedding_service.py
│   │   │   ├── llm_service.py
│   │   │   ├── document_service.py
│   │   │   ├── ingestion_service.py
│   │   │   ├── citation_service.py
│   │   │   └── storage_service.py
│   │   ├── repositories/
│   │   │   ├── user_repository.py
│   │   │   ├── document_repository.py
│   │   │   ├── chunk_repository.py
│   │   │   ├── conversation_repository.py
│   │   │   └── feedback_repository.py
│   │   ├── rag/
│   │   │   ├── parser/
│   │   │   ├── chunking/
│   │   │   ├── embeddings/
│   │   │   ├── retrieval/
│   │   │   ├── reranking/
│   │   │   ├── prompting/
│   │   │   └── grounding/
│   │   ├── models/
│   │   ├── schemas/
│   │   ├── middleware/
│   │   ├── utils/
│   │   └── db/
│   └── tests/
│
├── migrations/
├── scripts/
│   ├── seed_admin.py
│   └── seed_demo_data.py
├── docker-compose.yml
├── .env.example
├── README.md
└── specs.md
```

---

# 27. Environment Variables

The project must provide `.env.example`.

Example:

```text
# App
APP_ENV=development
APP_NAME=CampusAI
CLIENT_URL=http://localhost:3000

# Auth
JWT_SECRET=
JWT_EXPIRY_MINUTES=
PASSWORD_HASH_ROUNDS=

# Database
DATABASE_URL=

# Vector Search
VECTOR_DIMENSIONS=
TOP_K=
FINAL_CONTEXT_CHUNKS=
SIMILARITY_THRESHOLD=

# AI
LLM_PROVIDER=
LLM_MODEL=
EMBEDDING_PROVIDER=
EMBEDDING_MODEL=
LLM_API_KEY=
EMBEDDING_API_KEY=

# Storage
STORAGE_PROVIDER=local
STORAGE_BUCKET=
STORAGE_ACCESS_KEY=
STORAGE_SECRET_KEY=
STORAGE_ENDPOINT=

# Optional Redis
REDIS_URL=

# Limits
MAX_UPLOAD_SIZE_MB=
```

Secrets must never be committed.

---

# 28. Security Requirements

The application must:

- Hash passwords securely
- Validate all inputs
- Enforce authorization server-side
- Restrict admin APIs by role
- Validate uploaded files
- Enforce file size limits
- Sanitize file metadata
- Prevent path traversal
- Never expose secret keys to the browser
- Never log API keys
- Never expose raw tokens
- Use HTTPS in production
- Restrict CORS
- Apply rate limiting to authentication and chat APIs
- Prevent users from accessing another user's conversations
- Prevent students from modifying document indexes
- Store audit records for admin document operations
- Never expose internal prompts
- Never expose hidden chain-of-thought or internal reasoning
- Use parameterized database queries / ORM protections
- Return safe error messages

---

# 29. RAG Quality Requirements

RAG quality is not judged only by whether the chatbot returns an answer.

The implementation must make retrieval quality measurable.

## 29.1 Retrieval Metrics

Track:

- Recall@K
- Precision@K where labeled data is available
- MRR where labeled data is available
- Average retrieval score
- No-context rate

## 29.2 Generation Metrics

Track:

- Answer groundedness
- Citation correctness
- Answer relevance
- Unknown-question correctness
- User feedback rate

## 29.3 Evaluation Dataset

The project should include a small evaluation dataset containing:

```text
question
expected_document
expected_section
acceptable_answer_points
should_answer
```

At least these categories should be represented:

- Easy factual lookup
- Multi-step question
- Department-specific question
- Date / deadline question
- Policy question
- Question with no answer in KB
- Ambiguous question
- Conflicting-version question

---

# 30. Performance Requirements

Targets for the initial deployment:

## 30.1 API

Normal non-AI API responses should target:

```text
p95 < 500 ms
```

excluding file processing.

## 30.2 Retrieval

Vector retrieval should target:

```text
p95 < 500 ms
```

under the expected demo dataset.

## 30.3 Chat

Time to first generated token should be optimized for perceived responsiveness.

The UI must immediately show:

```text
Searching college information...
```

then:

```text
Generating answer...
```

rather than appearing frozen.

## 30.4 Document Processing

Large document processing must not block the request thread.

Use a background process or background queue for extraction/chunking/embedding when appropriate.

---

# 31. Logging, Monitoring, and Observability

Every request should have a request id.

Log:

- request id
- user id when authenticated
- route
- status code
- latency
- error code

For RAG requests, log safe diagnostic information such as:

- retrieval count
- selected chunk ids
- score ranges
- model names
- retrieval latency
- generation latency

Do not log:

- access tokens
- passwords
- private keys
- full sensitive documents
- hidden prompts
- raw secrets

---

# 32. Testing Requirements

## 32.1 Unit Tests

Must cover:

- Password hashing
- JWT validation
- Chunking
- Metadata generation
- Embedding service interface
- Similarity threshold logic
- Context packing
- Unknown-question detection
- Citation mapping
- Role authorization

## 32.2 Integration Tests

Must cover:

- Register → login → authenticated request
- Upload document → process → READY
- READY document → retrieval
- Question → retrieval → answer
- Question with no context → unknown answer
- Student accessing admin endpoint → 403
- User accessing another user's conversation → 403/404
- Document replacement / versioning
- Delete document → vectors removed or deactivated

## 32.3 End-to-End Tests

At least one complete browser test must cover:

```text
Register
→ Login
→ Open Chat
→ Ask a known question
→ Wait for streamed response
→ Verify answer
→ Verify source card
→ Open source
→ Give feedback
```

Admin E2E:

```text
Login as admin
→ Upload PDF
→ Wait for READY
→ Ask a question about the PDF
→ Verify answer contains source
```

---

# 33. Deployment Architecture

Production architecture:

```text
Browser
   ↓
CDN / HTTPS
   ↓
Next.js Frontend
   ↓
FastAPI Backend
   ├── PostgreSQL + pgvector
   ├── Object Storage
   ├── LLM Provider
   ├── Embedding Provider
   └── Optional Redis / Worker
```

The deployment must include:

- Environment-based configuration
- Database migrations
- Persistent storage
- HTTPS
- Error logging
- Health endpoint
- Restart behavior
- Production build

The README must contain exact deployment steps.

---

# 34. Development Phases

## Phase 1 — Project Foundation

Build:

- Repository structure
- Next.js frontend
- FastAPI backend
- PostgreSQL connection
- Alembic migrations
- Environment configuration
- Health check
- Basic UI shell

Exit condition:

- Frontend runs
- Backend runs
- Database connects
- `/api/health` works

## Phase 2 — Authentication

Build:

- Register
- Login
- JWT
- Logout
- `/auth/me`
- Student/admin roles
- Protected frontend routes

Exit condition:

- A user can authenticate
- Unauthorized requests are rejected
- Admin-only route protection works

## Phase 3 — Document Management

Build:

- Admin dashboard
- Upload
- File validation
- Storage
- Document records
- Versioning
- Processing state

Exit condition:

- Admin can upload a real document
- Document appears in dashboard

## Phase 4 — RAG Ingestion Pipeline

Build:

- PDF parser
- DOCX parser
- TXT/Markdown parser
- Text cleaning
- Chunking
- Metadata
- Embeddings
- pgvector storage

Exit condition:

- Uploaded document reaches READY
- Chunks and vectors exist in the database

## Phase 5 — Retrieval Engine

Build:

- Query embeddings
- Top-K vector search
- Similarity threshold
- Metadata filtering
- Source metadata return

Exit condition:

- Known questions retrieve the correct document chunks

## Phase 6 — LLM + Grounded Answering

Build:

- Prompt construction
- Context packing
- LLM service
- Source mapping
- Grounded answer
- Unknown-question handling

Exit condition:

- Known questions produce grounded answers
- Unknown questions produce safe "not found" responses

## Phase 7 — Chat and History

Build:

- Chat UI
- Streaming responses
- Conversations
- Message persistence
- Chat history
- Feedback

Exit condition:

- Student can have multiple persistent conversations

## Phase 8 — Admin Analytics and Quality

Build:

- Usage metrics
- Retrieval diagnostics
- Feedback dashboard
- Evaluation dataset
- Quality checks

Exit condition:

- Admin can inspect system quality

## Phase 9 — Security, Testing, and Deployment

Build:

- Rate limiting
- Security hardening
- Automated tests
- Docker
- Production environment
- Deployment
- README

Exit condition:

- End-to-end deployed application works

---

# 35. Definition of Done

A feature is not complete because its UI exists.

A feature is complete only when:

1. Frontend exists
2. Backend endpoint exists
3. Validation exists
4. Database persistence exists where required
5. Error states exist
6. Authorization exists where required
7. Tests exist for important behavior
8. The feature works against the real application stack

For RAG specifically, "chatbot complete" means:

```text
Real Document
→ Real Extraction
→ Real Chunking
→ Real Embeddings
→ Real Vector Search
→ Real Retrieved Context
→ Real LLM
→ Real Answer
→ Real Sources
```

A hard-coded sample response does not satisfy completion.

---

# 36. Final Acceptance Criteria

The project will be accepted only when all of the following are true.

## Authentication

- [ ] Student registration works
- [ ] Student login works
- [ ] Admin login works
- [ ] JWT authentication works
- [ ] Unauthorized access is blocked
- [ ] Role-based access works

## Documents

- [ ] Admin can upload PDF
- [ ] Admin can upload DOCX
- [ ] Admin can see processing status
- [ ] Document is processed automatically
- [ ] Chunks are stored
- [ ] Embeddings are stored
- [ ] Active version is searchable
- [ ] Old versions can be archived

## RAG

- [ ] Query embedding is generated
- [ ] pgvector similarity search is performed
- [ ] Top-K results are retrieved
- [ ] Threshold logic works
- [ ] Relevant chunks are sent to the LLM
- [ ] Answers are grounded in retrieved content
- [ ] Sources are returned
- [ ] Unknown questions are handled safely

## Chat

- [ ] New conversation works
- [ ] Messages persist
- [ ] Previous conversations can be reopened
- [ ] Streaming response works
- [ ] Context is preserved appropriately
- [ ] Feedback works

## Admin

- [ ] Document search works
- [ ] Document filtering works
- [ ] Retry processing works
- [ ] Archive/delete works
- [ ] Basic analytics works
- [ ] Feedback review works

## Deployment

- [ ] Frontend is deployed
- [ ] Backend is deployed
- [ ] Database is persistent
- [ ] Environment variables are configured
- [ ] HTTPS works
- [ ] Health endpoint works
- [ ] README contains setup instructions

---

# 37. Codex / AI Coding Agent Instructions

The AI coding agent must follow these rules.

## 37.1 General

- Treat `specs.md` as the source of truth.
- Implement phase by phase.
- Do not skip a phase without documenting the reason.
- Do not replace required architecture with a simpler fake implementation.
- Prefer simple, maintainable code.
- Avoid premature abstractions that are not needed.
- Keep naming consistent across frontend, backend, API, and database.

## 37.2 Backend

- Controllers/routes must remain thin.
- Business logic belongs in services.
- Database operations belong in repositories.
- Pydantic schemas must be separated from SQLAlchemy models.
- Provider SDKs must be wrapped behind services/interfaces.
- Do not call the database directly from controllers.
- Do not put vector search SQL throughout the codebase.
- Centralize configuration.

## 37.3 RAG

- Do not implement a fake retrieval step.
- Do not return the top document without performing similarity search.
- Do not hard-code answers.
- Do not let the LLM invent missing college information.
- Keep retrieval independently testable.
- Store source metadata with each chunk.
- Keep chunking deterministic and configurable.
- Do not discard page numbers unnecessarily.
- Make the embedding provider replaceable.
- Make the LLM provider replaceable.

## 37.4 Frontend

- Do not trust frontend role checks for security.
- Show loading, empty, success, and error states.
- Keep server/API logic outside presentation components where practical.
- Render citations from structured source objects.
- Do not parse arbitrary LLM text to reconstruct database identifiers.

## 37.5 Security

- Never commit secrets.
- Never print secrets.
- Never return password hashes.
- Never expose internal prompts.
- Never expose raw access tokens.
- Validate upload types and sizes.

## 37.6 Database

- Use migrations.
- Do not silently change production schema.
- Add indexes where required for common filters.
- Use foreign keys and cascading behavior deliberately.
- Keep vector dimension aligned with the configured embedding model.

## 37.7 Phase Completion Report

At the end of each phase, the coding agent must report:

```text
PHASE: <number and name>

Implemented:
- ...

Files created:
- ...

Files changed:
- ...

Database changes:
- ...

API changes:
- ...

Tests added:
- ...

Known limitations:
- ...

Verification:
- ...
```

---

# 38. Common Failure Modes to Avoid

## Failure 1 — "Chatbot" without RAG

Bad:

```text
Question → LLM → Answer
```

This does not satisfy the project.

Required:

```text
Question
→ Embedding
→ Vector Search
→ Retrieved Context
→ LLM
→ Answer + Source
```

## Failure 2 — Fake vector database

Do not store embeddings only to claim that vector search exists.

The system must actually perform similarity search against stored embeddings.

## Failure 3 — Upload without indexing

Uploading a PDF is not enough.

The document must be extracted, chunked, embedded, indexed, and marked READY.

## Failure 4 — Hallucinated answers

The application must not invent:

- Fees
- Exam dates
- Hostel rules
- Scholarship amounts
- Placement statistics
- Department policies
- Contact information

when the knowledge base does not support the claim.

## Failure 5 — No source references

A RAG response without traceable source information is incomplete for this project.

## Failure 6 — Admin-only logic in frontend

Hiding an admin page is not authorization.

The backend must enforce roles.

## Failure 7 — Everything in one file

Avoid giant routes containing:

- authentication
- database queries
- vector search
- prompt construction
- LLM calls

Separate concerns into services.

## Failure 8 — Over-engineering too early

Do not add Kafka, microservices, complex agent graphs, or unnecessary infrastructure before the core RAG path works.

---

# 39. Final Expected Outcome

The final CampusAI application should feel like a modern college information portal with a reliable AI assistant rather than a generic chatbot.

A student should be able to open the application, log in, ask:

> "When are the semester exams?"

The system should:

1. Receive the question.
2. Create an embedding.
3. Search the college vector database.
4. Retrieve the most relevant academic-calendar chunks.
5. Apply relevance filtering.
6. Build grounded context.
7. Generate an answer from that context.
8. Show the answer in the chat.
9. Show the exact document and page/section used.
10. Save the conversation.

If the knowledge base does not contain the requested information, the system should clearly say so rather than guessing.

An administrator should be able to upload a new notice or PDF and, after processing completes, have that document become part of the searchable knowledge base without modifying application code.

The final product must therefore demonstrate all of the following in one deployed system:

```text
Authentication
      ↓
College Document Management
      ↓
Text Extraction
      ↓
Chunking
      ↓
Embeddings
      ↓
PostgreSQL + pgvector
      ↓
Semantic Retrieval
      ↓
Optional Re-Ranking
      ↓
Grounded LLM Generation
      ↓
Answer + Sources
      ↓
Chat History + Feedback
      ↓
Admin Analytics
```

The project is successful only when the complete pipeline works with real uploaded college documents.

**Core principle:**

> **Do not build a chatbot that knows everything. Build a college assistant that knows what the college has actually provided, can show where its answer came from, and can honestly say when the answer is not available.**
