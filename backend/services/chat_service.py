from openai import OpenAI
from typing import AsyncGenerator
import os
from services.rag_service import RAGService
from services.admin_service import AdminService

class ChatService:
    def __init__(self, rag_service: RAGService, admin_service: AdminService):
        self.openai = OpenAI(api_key=os.getenv("OPENAI_API_KEY"))
        self.rag_service = rag_service
        self.admin_service = admin_service
        
    async def generate_response(
        self,
        user_message: str,
        context: str,
        system_prompt: str,
        industry: str
    ) -> str:
        """Generate response using GPT-4 with RAG context"""
        # Build the complete system prompt
        full_system_prompt = f"""{system_prompt}

You have access to the user's business documents. Use the following context from their uploaded documents to provide accurate, helpful responses:

{context if context else "No documents uploaded yet. Ask the user to upload their business documents for more personalized assistance."}

Remember to:
- Reference specific information from their documents when relevant
- Stay within your role as a {industry} business assistant
- Provide actionable, professional advice
- If you don't have relevant information in the context, ask clarifying questions"""
        
        messages = [
            {"role": "system", "content": full_system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        response = self.openai.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7,
            max_tokens=1000
        )
        
        return response.choices[0].message.content
        
    async def generate_stream_response(
        self,
        user_message: str,
        context: str,
        system_prompt: str,
        industry: str
    ) -> AsyncGenerator[str, None]:
        """Generate streaming response using GPT-4 with RAG context"""
        # Build the complete system prompt
        full_system_prompt = f"""{system_prompt}

You have access to the user's business documents. Use the following context from their uploaded documents to provide accurate, helpful responses:

{context if context else "No documents uploaded yet. Ask the user to upload their business documents for more personalized assistance."}

Remember to:
- Reference specific information from their documents when relevant
- Stay within your role as a {industry} business assistant
- Provide actionable, professional advice
- If you don't have relevant information in the context, ask clarifying questions"""
        
        messages = [
            {"role": "system", "content": full_system_prompt},
            {"role": "user", "content": user_message}
        ]
        
        stream = self.openai.chat.completions.create(
            model="gpt-4",
            messages=messages,
            temperature=0.7,
            max_tokens=1000,
            stream=True
        )
        
        for chunk in stream:
            if chunk.choices[0].delta.content:
                yield chunk.choices[0].delta.content

