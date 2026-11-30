# Knowly — Document-Based RAG Assistant

Knowly is a full-stack Retrieval-Augmented Generation (RAG) application that allows users to upload documents, retrieve relevant information, and ask questions about their content using a conversational AI interface.

The application combines semantic search with document processing and LLM-based response generation to provide answers grounded in uploaded documents.

## Features

- **Document Upload:** Upload PDF, Markdown, TXT, and HTML files.
- **Document Processing:** Extract and normalize text from uploaded documents.
- **Text Chunking:** Split documents into smaller chunks for retrieval.
- **Semantic Search:** Generate embeddings and retrieve relevant document chunks using vector similarity.
- **Reranking:** Rerank retrieved candidates to improve context selection.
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

## Future Improvements

- Retrieval and generation evaluation
- Improved retrieval strategies
- Authentication and user-specific document collections
- Production database support
- More comprehensive automated testing
- Observability and performance monitoring

## License

This project is currently intended as a portfolio and learning project.

## Screenshots

### Dashboard
![Knowly Dashboard](screenshots/dashboard.png)

### Document Management
![Knowly Documents](screenshots/documents.png)

### AI Chat
![Knowly AI Chat](screenshots/chat.png)