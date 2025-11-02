# DNA.cm - AI Business Assistant Platform MVP

A platform that creates personalized AI agents for small business owners. These agents are tailored to the user's industry and trained on their unique data (files, templates, documents).

## Features

- ✅ Industry selection (contractor, lawyer, therapist, etc.)
- ✅ File upload and parsing (PDF, DOCX, TXT)
- ✅ Context-aware chat interface with GPT-4
- ✅ RAG (Retrieval-Augmented Generation) with vector search
- ✅ Admin panel for managing industry system prompts

## Tech Stack

- **Frontend**: Next.js 14 (App Router), React, Tailwind CSS
- **Backend**: Python FastAPI
- **Vector DB**: Supabase (pgvector)
- **File Storage**: Supabase Storage
- **LLM**: OpenAI GPT-4 API
- **Embeddings**: OpenAI text-embedding-ada-002

## Project Structure

```
.
├── frontend/          # Next.js frontend application
├── backend/           # FastAPI backend application
├── docs/              # Technical documentation
└── README.md
```

## Quick Start

### Prerequisites

- Node.js 18+ and npm
- Python 3.11+
- Supabase account
- OpenAI API key

### Setup

1. **Backend Setup**:
```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
# Edit .env with your credentials
uvicorn main:app --reload
```

2. **Frontend Setup**:
```bash
cd frontend
npm install
cp .env.local.example .env.local
# Edit .env.local with your API URLs
npm run dev
```

### Environment Variables

**Backend (.env)**:
- `OPENAI_API_KEY`: Your OpenAI API key
- `SUPABASE_URL`: Your Supabase project URL
- `SUPABASE_KEY`: Your Supabase anon/service key
- `SUPABASE_SERVICE_KEY`: Supabase service role key (for admin operations)

**Frontend (.env.local)**:
- `NEXT_PUBLIC_API_URL`: Backend API URL (e.g., http://localhost:8000)
- `NEXT_PUBLIC_SUPABASE_URL`: Supabase project URL
- `NEXT_PUBLIC_SUPABASE_ANON_KEY`: Supabase anon key

## Documentation

See `docs/TECHNICAL_SPECIFICATION.md` for detailed architecture and implementation details.

## Deployment

The application can be deployed to:
- **Frontend**: Vercel, Railway, or any Node.js hosting
- **Backend**: Railway, Render, or any Python hosting
- **Database**: Supabase (managed)

See deployment documentation in `docs/DEPLOYMENT.md` for details.

