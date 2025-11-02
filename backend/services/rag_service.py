from openai import OpenAI
from typing import List, Dict, Optional
import os
from database.supabase_client import SupabaseClient

class RAGService:
    def __init__(self, supabase_client: SupabaseClient):
        self.openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.supabase = supabase_client.get_client()
        self.embedding_model = "text-embedding-ada-002"
        
    async def create_embedding(self, text: str) -> List[float]:
        """Create embedding for text using OpenAI"""
        response = self.openai.embeddings.create(
            model=self.embedding_model,
            input=text
        )
        return response.data[0].embedding
        
    async def ingest_chunk(self, text: str, metadata: Dict):
        """Store text chunk with embedding in vector database"""
        # Create embedding
        embedding = await self.create_embedding(text)
        
        # Store in Supabase (using pgvector)
        # Note: Supabase uses pgvector extension for vector storage
        document_data = {
            "content": text,
            "embedding": embedding,
            "metadata": metadata
        }
        
        # Insert into documents table with vector
        self.supabase.table("documents").insert(document_data).execute()
        
    async def retrieve_context(
        self,
        query: str,
        industry: str,
        session_id: Optional[str] = None,
        top_k: int = 5
    ) -> str:
        """Retrieve relevant context using vector similarity search"""
        # Create query embedding
        query_embedding = await self.create_embedding(query)
        
        # Build filter for industry and optional session_id
        filters = {"industry": industry}
        if session_id:
            filters["session_id"] = session_id
        
        # Vector similarity search using Supabase
        # Note: This requires pgvector extension and proper table setup
        # Using RPC call for vector similarity search
        try:
            response = self.supabase.rpc(
                "match_documents",
                {
                    "query_embedding": query_embedding,
                    "match_threshold": 0.7,
                    "match_count": top_k,
                    "filter_metadata": filters
                }
            ).execute()
            
            # Extract relevant chunks
            if response.data:
                chunks = [item["content"] for item in response.data]
                return "\n\n".join(chunks)
        except Exception as e:
            # Fallback: simple text search if vector search not available
            print(f"Vector search failed, using fallback: {e}")
            query = self.supabase.table("documents").select("content, metadata")
            
            # Apply filters
            query = query.eq("metadata->>industry", industry)
            if session_id:
                query = query.eq("metadata->>session_id", session_id)
            
            query = query.limit(top_k)
            response = query.execute()
            
            if response.data:
                chunks = [item["content"] for item in response.data]
                return "\n\n".join(chunks)
        
        return ""
        
    async def delete_document_embeddings(self, document_id: str):
        """Delete all embeddings for a document"""
        self.supabase.table("documents").delete().eq("metadata->>document_id", document_id).execute()

