#!/usr/bin/env python3
"""
FastAPI Backend for Wufeng Lin Family Historical Search & Chat
Provides REST API endpoints for semantic search and AI chat functionality
"""
import os
import uuid
from typing import List, Optional, Dict, Any
from datetime import datetime

import uvicorn
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import RedirectResponse
from pydantic import BaseModel
import chromadb
from sentence_transformers import SentenceTransformer
import google.generativeai as genai
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Initialize FastAPI app
app = FastAPI(
    title="Wufeng Lin Family API",
    description="Multilingual semantic search and AI chat for historical documents",
    version="1.0.0"
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3002", "http://localhost:3000"],  # Next.js dev server
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Root path redirect to API documentation
@app.get("/")
async def root():
    """Redirect to API documentation"""
    return RedirectResponse(url="/docs")

# Initialize Google Gemini client
google_api_key = os.getenv("GOOGLE_API_KEY")
if google_api_key:
    genai.configure(api_key=google_api_key)
else:
    print("Warning: GOOGLE_API_KEY not found in environment variables")

# Initialize models
multilingual_model = SentenceTransformer('paraphrase-multilingual-MiniLM-L12-v2')
english_model = SentenceTransformer('all-MiniLM-L6-v2')

def get_chroma_client():
    """Get ChromaDB client with persistent storage"""
    return chromadb.PersistentClient(path="../shared/chroma_db")

def get_embedding_model(language: str):
    """Get the appropriate embedding model based on language"""
    if language in ['zh', 'ja'] or language == 'auto':
        return multilingual_model
    else:
        return english_model

# Pydantic models
class SearchQuery(BaseModel):
    query: str
    language: Optional[str] = "all"
    limit: Optional[int] = 5

class SearchResult(BaseModel):
    collection: str
    language: str
    document: str
    metadata: Dict[str, Any]
    distance: float

class SearchResponse(BaseModel):
    query: str
    results: List[SearchResult]
    total_results: int

class ChatQuery(BaseModel):
    message: str
    language: Optional[str] = "auto"
    conversation_id: Optional[str] = None

class ChatResponse(BaseModel):
    message: str
    response: str
    sources: List[SearchResult]
    conversation_id: str
    language: str

@app.post("/search", response_model=SearchResponse)
async def search_endpoint(query: SearchQuery):
    """Search across multilingual historical documents"""
    try:
        client = get_chroma_client()
        
        # Determine collections to search based on language
        if query.language == "all":
            collections_to_search = [
                ("zh", "wufeng_lin_family_text"),
                ("en", "wufeng_lin_family_text_en"), 
                ("ja", "wufeng_lin_family_text_ja")
            ]
        elif query.language == "zh":
            collections_to_search = [("zh", "wufeng_lin_family_text")]
        elif query.language == "en":
            collections_to_search = [("en", "wufeng_lin_family_text_en")]
        elif query.language == "ja":
            collections_to_search = [("ja", "wufeng_lin_family_text_ja")]
        else:
            collections_to_search = [
                ("zh", "wufeng_lin_family_text"),
                ("en", "wufeng_lin_family_text_en"),
                ("ja", "wufeng_lin_family_text_ja")
            ]
        
        # Generate query embedding
        model = get_embedding_model(query.language)
        query_embedding = model.encode([query.query])[0].tolist()
        
        all_results = []
        
        for lang_code, collection_name in collections_to_search:
            try:
                collection = client.get_collection(collection_name)
                results = collection.query(
                    query_embeddings=[query_embedding],
                    n_results=query.limit or 5,
                    include=['documents', 'metadatas', 'distances']
                )
                
                # Process results safely
                documents = results.get('documents', [[]])[0]
                metadatas = results.get('metadatas', [[]])[0]
                distances = results.get('distances', [[]])[0]
                
                for i, doc in enumerate(documents):
                    metadata_dict = metadatas[i] if i < len(metadatas) else {}
                    distance_val = distances[i] if i < len(distances) else 0.0
                    
                    all_results.append(SearchResult(
                        collection=collection_name,
                        language=lang_code,
                        document=str(doc),
                        metadata=metadata_dict,
                        distance=float(distance_val)
                    ))
                        
            except Exception as e:
                print(f"Error searching {collection_name}: {e}")
                continue
        
        # Sort by distance (lower is better)
        all_results.sort(key=lambda x: x.distance)
        
        return SearchResponse(
            query=query.query,
            results=all_results[:query.limit],
            total_results=len(all_results)
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Search failed: {str(e)}")

@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(query: ChatQuery):
    """AI chat endpoint with RAG functionality"""
    try:
        # Generate conversation ID if not provided
        conversation_id = query.conversation_id or str(uuid.uuid4())
        
        # First, search for relevant documents
        search_query = SearchQuery(
            query=query.message,
            language=query.language,
            limit=5
        )
        search_response = await search_endpoint(search_query)
        relevant_docs = search_response.results
        
        # Prepare context for AI
        context_pieces = []
        for doc in relevant_docs[:3]:  # Use top 3 most relevant
            context_pieces.append(f"[{doc.language.upper()}] {doc.document}")
        
        context_text = "\n\n".join(context_pieces)
        
        # Generate AI response
        ai_response = await generate_ai_response(query.message, context_text, query.language)
        
        return ChatResponse(
            message=query.message,
            response=ai_response,
            sources=relevant_docs[:3],  # Return top 3 sources
            conversation_id=conversation_id,
            language=query.language or "auto"
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Chat failed: {str(e)}")

async def generate_ai_response(user_message: str, context: str, language: str = "auto") -> str:
    """Generate AI response using Google Gemini with RAG context"""
    try:
        # Determine response language preference
        lang_instruction = ""
        if language == "zh":
            lang_instruction = "Please respond in Chinese (Traditional)."
        elif language == "ja":
            lang_instruction = "Please respond in Japanese."
        elif language == "en":
            lang_instruction = "Please respond in English."
        else:
            lang_instruction = "Please respond in the same language as the user's question, or English if unclear."
        
        system_prompt = f"""You are a knowledgeable historian specializing in the Wufeng Lin Family (霧峰林家), a prominent Taiwanese family with significant cultural and political influence. 

Use the following historical documents as context to answer the user's question accurately and comprehensively:

{context}

Guidelines:
- Base your answers on the provided historical documents
- If the documents don't contain relevant information, say so clearly
- Provide specific details and citations when possible
- Be respectful of the historical and cultural significance
- {lang_instruction}
- If asked about topics outside the Wufeng Lin Family history, politely redirect to relevant topics"""

        # Combine system prompt and user message for Gemini
        full_prompt = f"{system_prompt}\n\nUser Question: {user_message}"
        
        # Initialize Gemini model
        model = genai.GenerativeModel('gemini-1.5-flash')
        
        # Generate response
        response = model.generate_content(
            full_prompt,
            generation_config=genai.types.GenerationConfig(
                max_output_tokens=500,
                temperature=0.7,
            )
        )
        
        return response.text
        
    except Exception as e:
        if "api key" in str(e).lower() or "authentication" in str(e).lower():
            return "I apologize, but I need a Google API key to provide AI-powered responses. Please set the GOOGLE_API_KEY environment variable."
        else:
            return f"I encountered an error while generating a response: {str(e)}"

@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        client = get_chroma_client()
        return {"status": "healthy", "chromadb": "connected"}
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"Service unhealthy: {str(e)}")

@app.get("/collections")
async def list_collections():
    """List available collections and their stats."""
    client = get_chroma_client()
    
    collections_info = []
    for collection in client.list_collections():
        try:
            count = collection.count()
            collections_info.append({
                "name": collection.name,
                "metadata": collection.metadata,
                "document_count": count
            })
        except Exception as e:
            collections_info.append({
                "name": collection.name,
                "error": str(e)
            })
    
    return {"collections": collections_info}

if __name__ == "__main__":
    print("🚀 Starting Wufeng Lin Family API Server...")
    print("📚 Multilingual semantic search & AI chat: Chinese, English, Japanese")
    print("🤖 AI Assistant powered by Google Gemini + RAG")
    print("🌐 API Server: http://localhost:8080")
    print("📖 API Docs: http://localhost:8080/docs")
    
    uvicorn.run(
        "web_interface:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
