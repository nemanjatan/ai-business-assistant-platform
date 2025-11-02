# DNA.cm - Technical Specification

## Executive Summary

DNA.cm is an AI-powered business assistant platform that creates personalized AI agents for small business owners. The MVP delivers core functionality including industry selection, document upload and processing, RAG-based context retrieval, and an intelligent chat interface powered by GPT-4.

**Version:** 1.0.0 MVP  
**Date:** November 2025  
**Author:** Nemanja Tanaskovic

---

## 1. Architecture Overview

### 1.1 System Architecture

The platform follows a modern microservices-inspired architecture with clear separation between frontend and backend:

```
┌─────────────────┐
│  Next.js Client │
│   (Frontend)    │
└────────┬────────┘
         │ HTTP/REST
         │
┌────────▼────────┐
│  FastAPI Server │
│   (Backend)     │
└────────┬────────┘
         │
    ┌────┴────┬──────────────┐
    │         │              │
┌───▼───┐ ┌──▼───┐    ┌─────▼─────┐
│Supabase│ │OpenAI│    │Supabase   │
│Storage │ │ GPT-4│    │Vector DB  │
│        │ │      │    │(pgvector) │
└────────┘ └──────┘    └───────────┘
```

### 1.2 Technology Stack

#### Frontend
- **Framework:** Next.js 14 (App Router)
- **Language:** TypeScript
- **Styling:** Tailwind CSS
- **UI Libraries:** React, Lucide Icons
- **File Upload:** React Dropzone
- **HTTP Client:** Axios

#### Backend
- **Framework:** FastAPI (Python)
- **Language:** Python 3.11+
- **LLM Integration:** OpenAI Python SDK
- **Vector Operations:** Supabase (pgvector)
- **File Parsing:** PyPDF2, python-docx
- **API:** RESTful API with async support

#### Infrastructure
- **Vector Database:** Supabase (PostgreSQL with pgvector extension)
- **File Storage:** Supabase Storage
- **LLM Provider:** OpenAI (GPT-4, text-embedding-ada-002)
- **Deployment:** Railway, Vercel, or similar

---

## 2. Core Components

### 2.1 Frontend Components

#### IndustrySelector
- **Purpose:** Allows users to select their business industry
- **Features:**
  - Fetches available industries from API
  - Visual selection grid
  - Persists selection for session

#### FileUploader
- **Purpose:** Upload and manage business documents
- **Features:**
  - Drag-and-drop interface
  - Support for PDF, DOCX, DOC, TXT
  - File size validation (10MB max)
  - Upload progress tracking
  - File list management

#### ChatInterface
- **Purpose:** Interactive chat with AI assistant
- **Features:**
  - Real-time message display
  - Streaming response support (optional)
  - Message history
  - Context-aware responses

#### AdminPanel
- **Purpose:** Manage industry system prompts
- **Features:**
  - Create/edit industry prompts
  - Default prompt templates
  - Prompt validation

### 2.2 Backend Services

#### RAGService
- **Responsibilities:**
  - Generate embeddings using OpenAI
  - Store embeddings in vector database
  - Perform similarity search
  - Retrieve relevant context chunks

#### FileService
- **Responsibilities:**
  - Upload files to Supabase Storage
  - Parse PDF, DOCX, TXT files
  - Extract text content
  - Chunk text for embedding
  - Manage document metadata

#### ChatService
- **Responsibilities:**
  - Integrate with OpenAI GPT-4
  - Combine system prompts with context
  - Generate chat responses
  - Support streaming responses

#### AdminService
- **Responsibilities:**
  - Manage industry definitions
  - CRUD operations for system prompts
  - Default industry templates

---

## 3. Data Flow

### 3.1 Document Upload Flow

```
User uploads file
    │
    ├─► FileService.upload_file()
    │   └─► Supabase Storage (documents bucket)
    │
    ├─► FileService.parse_file()
    │   └─► Extract text (PDF/DOCX/TXT)
    │
    ├─► FileService.ingest_document()
    │   ├─► Split text into chunks (1000 chars, 200 overlap)
    │   ├─► For each chunk:
    │   │   ├─► RAGService.create_embedding()
    │   │   │   └─► OpenAI text-embedding-ada-002
    │   │   └─► Store in documents table (vector + metadata)
    │   └─► Return success
```

### 3.2 Chat Flow (RAG)

```
User sends message
    │
    ├─► ChatService receives message
    │
    ├─► AdminService.get_industry_prompt()
    │   └─► Fetch industry-specific system prompt
    │
    ├─► RAGService.retrieve_context()
    │   ├─► Create query embedding
    │   ├─► Vector similarity search (match_documents RPC)
    │   ├─► Filter by industry + session_id
    │   └─► Return top-k relevant chunks
    │
    ├─► ChatService.generate_response()
    │   ├─► Combine system prompt + context + user message
    │   ├─► Call OpenAI GPT-4 API
    │   └─► Return response
    │
    └─► Response sent to frontend
```

### 3.3 Vector Search Process

1. **Query Embedding:** User message → OpenAI embedding → 1536-dim vector
2. **Similarity Search:** Cosine similarity using pgvector `<=>` operator
3. **Filtering:** Metadata filters (industry, session_id)
4. **Ranking:** Top-k results by similarity score
5. **Context Assembly:** Concatenate chunk contents

---

## 4. Database Schema

### 4.1 Tables

#### `industry_prompts`
- Stores industry-specific system prompts
- Fields: `id`, `industry`, `system_prompt`, `created_at`, `updated_at`

#### `documents`
- Stores document chunks with embeddings
- Fields: `id`, `content`, `embedding` (vector), `metadata` (JSONB), `created_at`
- Indexes:
  - Vector similarity: `ivfflat` index on `embedding`
  - Metadata: GIN index on `metadata`
  - Industry/session: Functional indexes on JSONB paths

### 4.2 Vector Search Function

```sql
match_documents(
    query_embedding vector(1536),
    match_threshold float,
    match_count int,
    filter_metadata jsonb
)
```

Returns documents with similarity scores above threshold, filtered by metadata.

---

## 5. RAG Implementation Details

### 5.1 Embedding Model
- **Model:** `text-embedding-ada-002`
- **Dimensions:** 1536
- **Provider:** OpenAI

### 5.2 Chunking Strategy
- **Chunk Size:** 1000 characters
- **Overlap:** 200 characters
- **Method:** Word-based splitting with overlap preservation
- **Rationale:** Balances context preservation with retrieval precision

### 5.3 Retrieval Strategy
- **Method:** Cosine similarity search
- **Top-k:** 5 chunks per query
- **Threshold:** 0.7 similarity minimum
- **Filtering:** Industry + optional session_id

### 5.4 Prompt Engineering

#### System Prompt Structure
```
[Industry-specific instructions]
+
You have access to the user's business documents. Use the following context:
[Retrieved document chunks]
+
Guidelines:
- Reference specific information from documents
- Stay within role as [industry] assistant
- Provide actionable advice
```

---

## 6. API Endpoints

### 6.1 Industry Management

**GET `/api/industries`**
- Returns list of available industries
- Response: `{industries: string[]}`

**GET `/api/industries/{industry}`**
- Returns system prompt for industry
- Response: `{industry: string, system_prompt: string}`

**POST `/api/industries`**
- Create/update industry prompt
- Body: `{industry: string, system_prompt: string}`
- Admin endpoint

### 6.2 File Management

**POST `/api/upload`**
- Upload and process document
- Form data: `file`, `industry`, `session_id`
- Response: `{message, filename, file_url}`

**GET `/api/documents/{session_id}`**
- Get documents for session
- Response: `{documents: Document[]}`

**DELETE `/api/documents/{document_id}`**
- Delete document and embeddings

### 6.3 Chat

**POST `/api/chat`**
- Send chat message
- Body: `{message: string, session_id: string, industry: string}`
- Response: `{response: string, session_id: string}`

**POST `/api/chat/stream`**
- Streaming chat response
- Server-Sent Events (SSE)
- Response: `data: {chunk: string}` events

---

## 7. Security Considerations

### 7.1 API Security
- CORS configured for frontend domains
- Input validation on all endpoints
- File type and size validation
- Rate limiting (recommended for production)

### 7.2 Data Privacy
- Session-based document isolation
- Industry-based filtering
- Supabase Row Level Security (RLS) recommended
- API keys stored as environment variables

### 7.3 File Security
- File type validation (whitelist)
- Size limits enforced
- Secure storage in Supabase Storage
- Virus scanning (recommended for production)

---

## 8. Deployment Architecture

### 8.1 Recommended Hosting

**Frontend:**
- Vercel (optimal for Next.js)
- Railway
- Netlify

**Backend:**
- Railway
- Render
- Fly.io
- AWS/GCP/Azure

**Database:**
- Supabase (managed PostgreSQL + pgvector)

### 8.2 Environment Variables

**Backend:**
```
OPENAI_API_KEY=sk-...
SUPABASE_URL=https://xxx.supabase.co
SUPABASE_KEY=eyJ...
SUPABASE_SERVICE_KEY=eyJ...
```

**Frontend:**
```
NEXT_PUBLIC_API_URL=https://api.example.com
NEXT_PUBLIC_SUPABASE_URL=https://xxx.supabase.co
NEXT_PUBLIC_SUPABASE_ANON_KEY=eyJ...
```

---

## 9. Performance Considerations

### 9.1 Vector Search
- IVFFlat index for fast approximate similarity search
- Index tuned for 100 lists (configurable)
- Query performance: ~50-100ms for typical queries

### 9.2 Caching Strategy
- Industry prompts cached in-memory (recommended)
- Document metadata cached per session
- Embeddings stored, not recomputed

### 9.3 Optimization Opportunities
- Batch embedding generation
- Async file processing
- Response streaming for better UX
- CDN for static assets

---

## 10. Scalability & Future Enhancements

### 10.1 Phase 1 (MVP) - ✅ Current
- Industry selection
- File upload and parsing
- Basic RAG chat
- Admin panel for prompts

### 10.2 Phase 2 (Recommended Next Steps)
- User authentication and accounts
- Multi-file document sets
- Conversation history persistence
- Advanced prompt templates
- Analytics dashboard

### 10.3 Phase 3 (Advanced Features)
- Fine-tuned models per industry
- Multi-modal support (images, tables)
- Collaboration features
- API for third-party integrations
- White-label solutions

### 10.4 Scalability Considerations
- Horizontal scaling of API servers
- Vector database sharding (if needed)
- CDN for file storage
- Load balancing
- Database connection pooling

---

## 11. Cost Estimation

### 11.1 Infrastructure Costs (Monthly)

**OpenAI API:**
- GPT-4: ~$0.03/1K input tokens, $0.06/1K output tokens
- Embeddings: ~$0.0001/1K tokens
- Estimated: $50-200/month (depends on usage)

**Supabase:**
- Free tier: 500MB database, 1GB storage
- Pro tier: $25/month (8GB database, 100GB storage)
- Estimated: $0-25/month

**Hosting:**
- Railway/Render: Free tier available, ~$5-20/month for production
- Vercel: Free tier available, ~$20/month for pro

**Total Estimated:** $75-245/month for moderate usage

### 11.2 Development Timeline

- **MVP Development:** 1-2 weeks
- **Testing & Refinement:** 3-5 days
- **Documentation:** 2-3 days
- **Deployment Setup:** 1-2 days

**Total:** 2-3 weeks from start to production-ready MVP

---

## 12. Testing Strategy

### 12.1 Unit Tests
- Service layer functions
- Utility functions
- API endpoint handlers

### 12.2 Integration Tests
- File upload pipeline
- RAG retrieval flow
- Chat generation flow

### 12.3 E2E Tests
- Full user workflow
- Industry selection → Upload → Chat

---

## 13. Monitoring & Observability

### 13.1 Recommended Tools
- Application monitoring: Sentry, LogRocket
- API monitoring: Uptime monitoring
- Vector search performance: Query logging
- Error tracking: Centralized logging

### 13.2 Key Metrics
- API response times
- Vector search latency
- File upload success rate
- Chat message success rate
- Token usage (OpenAI)

---

## 14. Conclusion

This technical specification outlines a scalable, production-ready architecture for DNA.cm MVP. The system leverages modern technologies (Next.js, FastAPI, Supabase, OpenAI) to deliver a robust AI assistant platform with RAG capabilities.

The modular design allows for easy extension and scaling as the platform grows. Key strengths include:
- Clean separation of concerns
- Efficient vector search implementation
- Flexible prompt system
- Modern, maintainable codebase

For questions or clarifications, please reach out to the development team.

---

## Appendix A: Setup Instructions

See `README.md` in the project root for detailed setup instructions.

## Appendix B: Database Migration

Run `backend/database/schema.sql` in your Supabase SQL editor to set up the database schema.

## Appendix C: API Documentation

Interactive API documentation available at `/docs` endpoint when FastAPI server is running (Swagger UI).

