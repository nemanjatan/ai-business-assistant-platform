from fastapi import FastAPI, File, UploadFile, HTTPException, Depends
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import List, Optional
import os
from dotenv import load_dotenv
import json

from services.rag_service import RAGService
from services.file_service import FileService
from services.admin_service import AdminService
from services.chat_service import ChatService
from database.supabase_client import SupabaseClient

load_dotenv()

app = FastAPI(title="DNA.cm API", version="1.0.0")

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000", "http://localhost:3001"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize services
supabase_client = SupabaseClient()
rag_service = RAGService(supabase_client)
file_service = FileService(supabase_client, rag_service)
admin_service = AdminService(supabase_client)
chat_service = ChatService(rag_service, admin_service)

# Pydantic models
class ChatMessage(BaseModel):
    message: str
    session_id: Optional[str] = None
    industry: str

class IndustryPrompt(BaseModel):
    industry: str
    system_prompt: str

class IndustryResponse(BaseModel):
    industries: List[str]

@app.get("/")
async def root():
    return {"message": "DNA.cm API", "version": "1.0.0"}

@app.get("/api/industries", response_model=IndustryResponse)
async def get_industries():
    """Get list of available industries"""
    industries = await admin_service.get_industries()
    return IndustryResponse(industries=industries)

@app.post("/api/industries")
async def create_industry(industry_prompt: IndustryPrompt):
    """Create or update industry system prompt (Admin)"""
    try:
        await admin_service.upsert_industry_prompt(
            industry_prompt.industry,
            industry_prompt.system_prompt
        )
        return {"message": f"Industry '{industry_prompt.industry}' prompt updated"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/industries/{industry}")
async def get_industry_prompt(industry: str):
    """Get system prompt for an industry"""
    prompt = await admin_service.get_industry_prompt(industry)
    if not prompt:
        raise HTTPException(status_code=404, detail="Industry not found")
    return {"industry": industry, "system_prompt": prompt}

@app.post("/api/upload")
async def upload_file(
    file: UploadFile = File(...),
    industry: str = None,
    session_id: Optional[str] = None
):
    """Upload and process a business file"""
    if not industry:
        raise HTTPException(status_code=400, detail="Industry is required")
    
    try:
        # Save file to Supabase Storage
        file_url = await file_service.upload_file(file, session_id)
        
        # Parse and extract text
        text_content = await file_service.parse_file(file)
        
        # Create embeddings and store in vector DB
        await file_service.ingest_document(
            content=text_content,
            metadata={
                "filename": file.filename,
                "industry": industry,
                "session_id": session_id,
                "file_url": file_url
            }
        )
        
        return {
            "message": "File uploaded and processed successfully",
            "filename": file.filename,
            "file_url": file_url
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat")
async def chat(chat_message: ChatMessage):
    """Chat with the AI assistant"""
    try:
        # Get industry system prompt
        system_prompt = await admin_service.get_industry_prompt(chat_message.industry)
        if not system_prompt:
            raise HTTPException(status_code=404, detail=f"Industry '{chat_message.industry}' not found")
        
        # Retrieve relevant context from vector DB
        relevant_context = await rag_service.retrieve_context(
            query=chat_message.message,
            industry=chat_message.industry,
            session_id=chat_message.session_id,
            top_k=5
        )
        
        # Generate response using GPT-4
        response = await chat_service.generate_response(
            user_message=chat_message.message,
            context=relevant_context,
            system_prompt=system_prompt,
            industry=chat_message.industry
        )
        
        return {
            "response": response,
            "session_id": chat_message.session_id
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/api/chat/stream")
async def chat_stream(chat_message: ChatMessage):
    """Stream chat response from AI assistant"""
    try:
        # Get industry system prompt
        system_prompt = await admin_service.get_industry_prompt(chat_message.industry)
        if not system_prompt:
            raise HTTPException(status_code=404, detail=f"Industry '{chat_message.industry}' not found")
        
        # Retrieve relevant context from vector DB
        relevant_context = await rag_service.retrieve_context(
            query=chat_message.message,
            industry=chat_message.industry,
            session_id=chat_message.session_id,
            top_k=5
        )
        
        # Stream response
        async def generate():
            async for chunk in chat_service.generate_stream_response(
                user_message=chat_message.message,
                context=relevant_context,
                system_prompt=system_prompt,
                industry=chat_message.industry
            ):
                yield f"data: {json.dumps({'chunk': chunk})}\n\n"
            yield "data: [DONE]\n\n"
        
        return StreamingResponse(generate(), media_type="text/event-stream")
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/documents/{session_id}")
async def get_documents(session_id: str):
    """Get list of documents for a session"""
    try:
        documents = await file_service.get_session_documents(session_id)
        return {"documents": documents}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/documents/{document_id}")
async def delete_document(document_id: str):
    """Delete a document and its embeddings"""
    try:
        await file_service.delete_document(document_id)
        return {"message": "Document deleted successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)

