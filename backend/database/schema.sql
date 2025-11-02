-- DNA.cm Database Schema for Supabase (PostgreSQL with pgvector)

-- Enable pgvector extension
CREATE EXTENSION IF NOT EXISTS vector;

-- Industry prompts table
CREATE TABLE IF NOT EXISTS industry_prompts (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    industry VARCHAR(100) UNIQUE NOT NULL,
    system_prompt TEXT NOT NULL,
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
    updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Documents table with vector embeddings
CREATE TABLE IF NOT EXISTS documents (
    id UUID PRIMARY KEY DEFAULT gen_random_uuid(),
    content TEXT NOT NULL,
    embedding vector(1536), -- OpenAI ada-002 embeddings are 1536 dimensions
    metadata JSONB DEFAULT '{}',
    created_at TIMESTAMP WITH TIME ZONE DEFAULT NOW()
);

-- Create index for vector similarity search
CREATE INDEX IF NOT EXISTS documents_embedding_idx ON documents 
USING ivfflat (embedding vector_cosine_ops)
WITH (lists = 100);

-- Create index for metadata filtering
CREATE INDEX IF NOT EXISTS documents_metadata_idx ON documents USING GIN (metadata);

-- Create index for industry and session_id filtering
CREATE INDEX IF NOT EXISTS documents_metadata_industry_idx ON documents ((metadata->>'industry'));
CREATE INDEX IF NOT EXISTS documents_metadata_session_idx ON documents ((metadata->>'session_id'));

-- Function for vector similarity search
CREATE OR REPLACE FUNCTION match_documents(
    query_embedding vector(1536),
    match_threshold float,
    match_count int,
    filter_metadata jsonb DEFAULT '{}'::jsonb
)
RETURNS TABLE (
    id uuid,
    content text,
    metadata jsonb,
    similarity float
)
LANGUAGE plpgsql
AS $$
BEGIN
    RETURN QUERY
    SELECT
        documents.id,
        documents.content,
        documents.metadata,
        1 - (documents.embedding <=> query_embedding) AS similarity
    FROM documents
    WHERE
        documents.embedding IS NOT NULL
        AND 1 - (documents.embedding <=> query_embedding) > match_threshold
        AND (filter_metadata = '{}'::jsonb OR documents.metadata @> filter_metadata)
    ORDER BY documents.embedding <=> query_embedding
    LIMIT match_count;
END;
$$;

-- Insert default industry prompts
INSERT INTO industry_prompts (industry, system_prompt) VALUES
('contractor', 'You are an AI assistant specialized in helping contractors manage their business. You provide advice on:
- Project management and scheduling
- Client communication and proposals
- Pricing and estimates
- Building codes and regulations
- Safety protocols and best practices
- Team management and subcontractors

Always be professional, practical, and safety-conscious in your responses.')
ON CONFLICT (industry) DO NOTHING;

INSERT INTO industry_prompts (industry, system_prompt) VALUES
('lawyer', 'You are an AI assistant specialized in supporting legal professionals. You help with:
- Legal research and case analysis
- Document preparation and review
- Client communication and consultation
- Time tracking and billing
- Legal writing and briefs
- Case management

Always emphasize the importance of professional legal counsel and never provide specific legal advice.')
ON CONFLICT (industry) DO NOTHING;

INSERT INTO industry_prompts (industry, system_prompt) VALUES
('therapist', 'You are an AI assistant specialized in supporting mental health professionals. You help with:
- Session planning and notes
- Treatment planning
- Client communication
- Professional development
- Practice management
- Ethical considerations

Always maintain confidentiality and emphasize the importance of professional mental health services.')
ON CONFLICT (industry) DO NOTHING;

-- Create storage bucket for documents
-- Note: Run this in Supabase dashboard or via Supabase client
-- INSERT INTO storage.buckets (id, name, public) VALUES ('documents', 'documents', true);

