# Knowly — Document-Based RAG Assistant

Knowly is a full-stack Retrieval-Augmented Generation (RAG) application. Upload documents, then ask questions in a conversational interface and get answers grounded in your files, with source references. If the documents don't contain relevant context, Knowly says so instead of guessing.

The application combines semantic search with document processing and LLM-based response generation to provide answers grounded in uploaded documents.

**Stack:** Python · FastAPI · LangChain · ChromaDB · Sentence Transformers · Groq (`openai/gpt-oss-120b`) · Next.js · TypeScript

## Screenshots

### Dashboard
![Knowly Dashboard](screenshots/dashboard.png)

### Document Management
![Knowly Documents](screenshots/documents.png)

### AI Chat
![Knowly AI Chat](screenshots/chat.png)

## Features

- **Document Upload:** Upload PDF, Markdown, TXT, and HTML files.
- **Document Processing:** Extract and normalize text from uploaded documents.
- **Text Chunking:** Split documents into smaller chunks for retrieval.
- **Chunking strategies:** fixed-size, recursive and semantic chunking are implemented. Recursive chunking (1000 characters, 200 overlap) is the default.
- **Semantic Search:** Generate embeddings and retrieve relevant document chunks using vector similarity.
- **Reranking:** Rerank retrieved candidates to improve context selection.
- **Grounded generation:** answers come from retrieved context only, with source references. When no relevant context is found, the app declines to answer rather than producing an unsupported response.
- **Context-Aware Generation:** Generate responses using retrieved document context.
- **Source References:** Associate generated answers with their source documents.
- **Document Management:** View uploaded documents and delete documents with their associated data.
- **Dashboard:** View document counts, embedded documents, processed chunks, and recent uploads.
- **Duplicate Detection:** Use SHA-256 file hashes to identify duplicate uploads.

## Tech Stack

| Layer | Technologies |
|---|---|
| Frontend | Next.js, React, TypeScript, Tailwind CSS |
| Backend | Python, FastAPI |
| Database | SQLite, SQLAlchemy, aiosqlite |
| Vector Database | ChromaDB |
| Embeddings | Sentence Transformers |
| Embedding Model | `sentence-transformers/all-MiniLM-L6-v2` |
| LLM | Groq API |
| Package Management | uv |

## Design Decisions

**Why `all-MiniLM-L6-v2` for embeddings?**
It balances retrieval quality and efficiency. It produces compact 384-dimensional vectors and runs locally, so there are no embedding API costs and no network latency on ingestion.

**Why rerank after retrieval?**
Vector search is fast but ranks only by embedding similarity, which can miss what actually answers the question. A cross-encoder (cross-encoder/ms-marco-MiniLM-L-6-v2) scores each query and chunk pair together, which is more precise. It runs only on the top candidates, not the whole collection, so the extra compute stays small.

**Why recursive chunking at 1000 characters with 200 overlap?**
Recursive splitting breaks text at natural boundaries (paragraphs, then sentences) before falling back to raw length, which keeps chunks coherent. The 200-character overlap stops an answer from being cut in half at a chunk boundary.

**Why ChromaDB?**
It is a purpose-built vector store with persistent local storage and similarity search, and it integrates directly with the Python pipeline. I didn't need to build indexing and retrieval infrastructure myself.

**Why SQLite for metadata?**
Document metadata, processing status and chunk records are relational data. SQLite with SQLAlchemy gives transactions and relational queries with no separate database server, and it keeps application data separate from vector storage.

**Why SHA-256 for duplicate detection?**
The hash fingerprints file content regardless of filename. Comparing it against existing records before processing avoids extracting, chunking and embedding the same file twice.


## Architecture

```text
                 User
                  |
                  v
          Next.js Frontend
                  |
             REST API
                  |
                  v
             FastAPI
                  |
        +---------+---------+
        |                   |
        v                   v
  Document Pipeline     Query Pipeline
        |                   |
   Text Extraction      Query Embedding
        |                   |
   Text Normalization   Vector Retrieval
        |                   |
   Text Chunking        Candidate Reranking
        |                   |
   Embedding Generation Context Building
        |                   |
        v                   v
     ChromaDB          Groq LLM
                            |
                            v
                    Contextual Answer
                            |
                            v
                       Frontend
```

## RAG Pipeline

### Document Ingestion

1. Validate the uploaded file type and size.
2. Calculate a SHA-256 hash to detect duplicate files.
3. Extract text from the uploaded document.
4. Normalize the extracted content.
5. Split the content into smaller chunks.
6. Generate embeddings for the chunks.
7. Store document metadata and chunk information in SQLite.
8. Store vectors in ChromaDB.

### Question Answering

1. Receive a user's question through the API.
2. Generate an embedding for the query.
3. Retrieve relevant document chunks from ChromaDB.
4. Rerank retrieved candidates.
5. Build context from the selected chunks.
6. Pass the question and context to the Groq LLM.
7. Return the generated response with source references.

## Project Structure

```text
Knowly/
│
├── frontend/
│   ├── src/
│   │   ├── app/
│   │   │   ├── page.tsx
│   │   │   ├── chat/
│   │   │   └── documents/
│   │   ├── components/
│   │   └── lib/
│   └── package.json
│
├── src/
│   └── knowly/
│       ├── api/
│       │   ├── routes/
│       │   └── schemas/
│       ├── chunking/
│       ├── core/
│       ├── db/
│       │   └── repositories/
│       ├── documents/
│       ├── embeddings/
│       ├── generation/
│       ├── ingestion/
│       │   └── loaders/
│       ├── llm/
│       ├── retrieval/
│       ├── vectorstore/
│       └── main.py
│
├── scripts/
├── tests/
├── data/
├── storage/
├── pyproject.toml
├── uv.lock
└── README.md
```

## Getting Started

### Prerequisites

- Python 3.14
- uv
- Node.js and npm
- A Groq API key

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd Knowly
```

### 2. Configure the backend

Create a virtual environment and install dependencies:

```bash
uv sync
```

Create a `.env` file in the project root using `.env.example` as a template.

Add your Groq API key:

```env
GROQ_API_KEY=your_groq_api_key
```

### 3. Start the backend

```bash
uv run uvicorn src.knowly.main:app --reload
```

Backend API:

```text
http://localhost:8000
```

Interactive API documentation:

```text
http://localhost:8000/docs
```

### 4. Configure the frontend

Open a new terminal:

```bash
cd frontend
npm install
```

Create `frontend/.env.local`:

```env
NEXT_PUBLIC_API_URL=http://localhost:8000/api/v1
```

### 5. Start the frontend

```bash
npm run dev
```

Frontend:

```text
http://localhost:3000
```

## API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/v1/health/` | Health check |
| GET | `/api/v1/dashboard/stats` | Dashboard statistics |
| POST | `/api/v1/documents` | Upload a document |
| GET | `/api/v1/documents` | List documents |
| GET | `/api/v1/documents/{document_id}` | Retrieve document details |
| DELETE | `/api/v1/documents/{document_id}` | Delete a document |
| POST | `/api/v1/query` | Ask a question |

See the interactive FastAPI documentation at `/docs` for request and response schemas.

## Configuration

The application uses environment variables for configuration.

| Variable | Purpose |
|---|---|
| `GROQ_API_KEY` | Authentication for the Groq API |
| `GROQ_MODEL_NAME` | LLM model identifier |
| `GROQ_TEMPERATURE` | Response generation temperature |
| `DATABASE_URL` | SQLAlchemy database connection |
| `EMBEDDING_MODEL` | Sentence Transformer model |
| `CHROMA_PERSIST_DIRECTORY` | ChromaDB storage directory |
| `RAW_DOCUMENTS_DIRECTORY` | Original uploaded document storage |
| `PROCESSED_DOCUMENTS_DIRECTORY` | Processed document storage |
| `TEMP_UPLOAD_DIRECTORY` | Temporary upload storage |
| `CORS_ORIGINS` | Allowed frontend origins |

## Limitations

- Single-user: there is no authentication or per-user document collections yet.
- Local storage: SQLite and ChromaDB persist on disk and are not set up for multi-instance deployment.
- No automated retrieval or answer-quality evaluation yet (see below).


## Future Improvements

- Retrieval and generation evaluation
- Improved retrieval strategies
- Authentication and user-specific document collections
- Production database support
- More comprehensive automated testing
- Observability and performance monitoring

## License

This project is currently intended as a portfolio and learning project.



