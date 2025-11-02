import io
from fastapi import UploadFile
from typing import List, Dict, Optional
from pypdf2 import PdfReader
from docx import Document
import uuid
from database.supabase_client import SupabaseClient
from services.rag_service import RAGService

class FileService:
    def __init__(self, supabase_client: SupabaseClient, rag_service: RAGService):
        self.supabase = supabase_client.get_client()
        self.rag_service = rag_service
        
    async def upload_file(self, file: UploadFile, session_id: Optional[str] = None) -> str:
        """Upload file to Supabase Storage"""
        file_ext = file.filename.split('.')[-1]
        file_name = f"{uuid.uuid4()}.{file_ext}"
        
        # Read file content
        contents = await file.read()
        
        # Upload to Supabase Storage
        storage_path = f"documents/{session_id or 'general'}/{file_name}"
        result = self.supabase.storage.from_("documents").upload(
            storage_path,
            contents,
            file_options={"content-type": file.content_type}
        )
        
        # Get public URL
        public_url = self.supabase.storage.from_("documents").get_public_url(storage_path)
        return public_url
        
    async def parse_file(self, file: UploadFile) -> str:
        """Parse file and extract text content"""
        await file.seek(0)  # Reset file pointer
        contents = await file.read()
        file_ext = file.filename.split('.')[-1].lower()
        
        text_content = ""
        
        if file_ext == "pdf":
            pdf_reader = PdfReader(io.BytesIO(contents))
            text_content = "\n".join([page.extract_text() for page in pdf_reader.pages])
        elif file_ext in ["docx", "doc"]:
            doc = Document(io.BytesIO(contents))
            text_content = "\n".join([para.text for para in doc.paragraphs])
        elif file_ext == "txt":
            text_content = contents.decode("utf-8")
        else:
            raise ValueError(f"Unsupported file type: {file_ext}")
        
        return text_content
        
    async def ingest_document(self, content: str, metadata: Dict):
        """Store document embeddings in vector database"""
        # Split content into chunks
        chunks = self._split_text(content, chunk_size=1000, overlap=200)
        
        # Create embeddings and store each chunk
        for i, chunk in enumerate(chunks):
            await self.rag_service.ingest_chunk(
                text=chunk,
                metadata={
                    **metadata,
                    "chunk_index": i,
                    "total_chunks": len(chunks)
                }
            )
            
    def _split_text(self, text: str, chunk_size: int = 1000, overlap: int = 200) -> List[str]:
        """Split text into overlapping chunks"""
        chunks = []
        words = text.split()
        
        current_chunk = []
        current_length = 0
        
        for word in words:
            word_length = len(word) + 1  # +1 for space
            if current_length + word_length > chunk_size and current_chunk:
                chunks.append(" ".join(current_chunk))
                # Start new chunk with overlap
                overlap_words = current_chunk[-overlap//10:] if len(current_chunk) > overlap//10 else current_chunk
                current_chunk = overlap_words + [word]
                current_length = sum(len(w) + 1 for w in current_chunk)
            else:
                current_chunk.append(word)
                current_length += word_length
                
        if current_chunk:
            chunks.append(" ".join(current_chunk))
            
        return chunks
        
    async def get_session_documents(self, session_id: str) -> List[Dict]:
        """Get all documents for a session"""
        response = self.supabase.table("documents").select("*").eq("session_id", session_id).execute()
        return response.data if response.data else []
        
    async def delete_document(self, document_id: str):
        """Delete document and its embeddings"""
        # Get document metadata
        doc_response = self.supabase.table("documents").select("*").eq("id", document_id).execute()
        
        if doc_response.data:
            # Delete from vector store (by metadata filter)
            await self.rag_service.delete_document_embeddings(document_id)
            
            # Delete from documents table
            self.supabase.table("documents").delete().eq("id", document_id).execute()

