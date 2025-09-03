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
from pydantic import BaseModel
import chromadb
from sentence_transformers import SentenceTransformer
import openai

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

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import chromadb
from chromadb.config import Settings
from sentence_transformers import SentenceTransformer
from typing import List, Dict, Any, Optional
import uvicorn
import os
import openai


app = FastAPI(
    title="Wufeng Lin Family Search & Chat",
    description="Multilingual semantic search and AI chatbot for Chinese, English, and Japanese historical texts",
    version="1.0.0"
)

# Initialize OpenAI client
openai.api_key = os.getenv("OPENAI_API_KEY")

# Initialize sentence transformer models (same as pipeline)
MODEL_MULTILINGUAL = "paraphrase-multilingual-MiniLM-L12-v2"
MODEL_ENGLISH = "all-MiniLM-L6-v2"

# Global model cache
_model_cache = {}

def get_sentence_transformer(model_name: str) -> SentenceTransformer:
    """Get or create a cached sentence transformer model."""
    if model_name not in _model_cache:
        _model_cache[model_name] = SentenceTransformer(model_name)
    return _model_cache[model_name]

def sentence_embedding(text: str, language: str = "multilingual") -> List[float]:
    """Create sentence embeddings using sentence-transformers."""
    # Choose appropriate model based on language
    if language == "en":
        model = get_sentence_transformer(MODEL_ENGLISH)
    else:
        # Use multilingual model for Chinese, Japanese, and mixed content
        model = get_sentence_transformer(MODEL_MULTILINGUAL)
    
    # Generate embedding
    embedding = model.encode(text, convert_to_tensor=False)
    return embedding.tolist()


# Pydantic models
class SearchQuery(BaseModel):
    query: str
    language: Optional[str] = "all"  # "all", "zh", "en", "ja"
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
    language: Optional[str] = "auto"  # "auto", "zh", "en", "ja"
    conversation_id: Optional[str] = None


class ChatResponse(BaseModel):
    message: str
    response: str
    sources: List[SearchResult]
    conversation_id: str
    language: str


def get_chroma_client():
    """Get ChromaDB client."""
    try:
        # Use persistent client to match pipeline setup
        chroma_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), "pipeline", "chroma_db")
        return chromadb.PersistentClient(
            path=chroma_path,
            settings=Settings(
                allow_reset=True,
                anonymized_telemetry=False
            )
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"ChromaDB connection failed: {str(e)}")


def search_documents(query: str, language: str = "auto", limit: int = 5) -> List[SearchResult]:
    """Search documents using semantic similarity."""
    client = get_chroma_client()
    results = []
    
    # Define collections to search
    collections_to_search = []
    if language == "all" or language == "auto":
        collections_to_search = [
            ("wufeng_lin_family_text", "zh"),
            ("wufeng_lin_family_text_en", "en"),
            ("wufeng_lin_family_text_ja", "ja")
        ]
    elif language == "zh":
        collections_to_search = [("wufeng_lin_family_text", "zh")]
    elif language == "en":
        collections_to_search = [("wufeng_lin_family_text_en", "en")]
    elif language == "ja":
        collections_to_search = [("wufeng_lin_family_text_ja", "ja")]
    
    # Generate query embedding
    query_embedding = sentence_embedding(query, language if language != "all" and language != "auto" else "multilingual")
    
    for collection_name, lang in collections_to_search:
        try:
            collection = client.get_collection(collection_name)
            search_results = collection.query(
                query_embeddings=[query_embedding],
                n_results=limit,
                include=['documents', 'metadatas', 'distances']
            )
            
            if search_results['documents'] and search_results['documents'][0]:
                for doc, metadata, distance in zip(
                    search_results['documents'][0],
                    search_results['metadatas'][0],
                    search_results['distances'][0]
                ):
                    results.append(SearchResult(
                        collection=collection_name,
                        language=lang,
                        document=doc,
                        metadata=metadata,
                        distance=distance
                    ))
        except Exception as e:
            print(f"Error searching collection {collection_name}: {e}")
            continue
    
    # Sort by distance and limit results
    results.sort(key=lambda x: x.distance)
    return results[:limit]


async def generate_ai_response(question: str, context_docs: List[SearchResult], language: str = "auto") -> str:
    """Generate AI response using OpenAI with RAG context."""
    if not openai.api_key:
        return "AI功能需要设置OPENAI_API_KEY环境变量。/ AI functionality requires OPENAI_API_KEY environment variable to be set."
    
    # Prepare context from retrieved documents
    context_text = ""
    for i, doc in enumerate(context_docs[:3]):  # Use top 3 documents
        context_text += f"文档{i+1} (Document {i+1}):\n{doc.document}\n\n"
    
    # Determine response language based on question
    if language == "auto":
        # Simple language detection based on character presence
        if any('\u4e00' <= char <= '\u9fff' for char in question):
            response_language = "Chinese"
        elif any('\u3040' <= char <= '\u309f' or '\u30a0' <= char <= '\u30ff' for char in question):
            response_language = "Japanese"
        else:
            response_language = "English"
    else:
        lang_map = {"zh": "Chinese", "en": "English", "ja": "Japanese"}
        response_language = lang_map.get(language, "English")
    
    # Create prompt
    system_prompt = f"""You are a knowledgeable historian specializing in the Wufeng Lin Family (霧峰林家), one of Taiwan's most prominent historical families. 

Based on the provided historical documents, answer the user's question accurately and comprehensively. Please respond in {response_language}.

Key guidelines:
- Use only information from the provided documents
- If the documents don't contain relevant information, say so honestly
- Provide specific details and context when available
- Maintain historical accuracy
- Be engaging and educational

Historical Context Documents:
{context_text}"""

    user_prompt = f"Question: {question}"
    
    try:
        response = openai.chat.completions.create(
            model="gpt-3.5-turbo",
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            max_tokens=1000,
            temperature=0.7
        )
        return response.choices[0].message.content
    except Exception as e:
        return f"AI响应生成错误: {str(e)} / Error generating AI response: {str(e)}"


@app.get("/", response_class=HTMLResponse)
async def search_interface():
    """Serve the search interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Wufeng Lin Family Search & Chat</title>
        <style>
            body {
                font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
                max-width: 1200px;
                margin: 0 auto;
                padding: 20px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                min-height: 100vh;
            }
            .container {
                background: white;
                border-radius: 15px;
                padding: 30px;
                box-shadow: 0 20px 40px rgba(0,0,0,0.1);
            }
            h1 {
                text-align: center;
                color: #333;
                margin-bottom: 10px;
                font-size: 2.5em;
            }
            .subtitle {
                text-align: center;
                color: #666;
                margin-bottom: 30px;
                font-size: 1.1em;
            }
            .tabs {
                display: flex;
                margin-bottom: 30px;
                border-bottom: 2px solid #eee;
            }
            .tab {
                padding: 15px 30px;
                cursor: pointer;
                border-bottom: 3px solid transparent;
                transition: all 0.3s;
                font-weight: bold;
                color: #666;
            }
            .tab.active {
                color: #667eea;
                border-bottom-color: #667eea;
            }
            .tab:hover {
                background: #f8f9fa;
            }
            .tab-content {
                display: none;
            }
            .tab-content.active {
                display: block;
            }
            .search-box {
                display: flex;
                gap: 10px;
                margin-bottom: 20px;
                flex-wrap: wrap;
            }
            input[type="text"] {
                flex: 1;
                padding: 15px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
                min-width: 300px;
            }
            select {
                padding: 15px;
                border: 2px solid #ddd;
                border-radius: 8px;
                font-size: 16px;
                background: white;
            }
            button {
                padding: 15px 30px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
                border: none;
                border-radius: 8px;
                cursor: pointer;
                font-size: 16px;
                font-weight: bold;
                transition: transform 0.2s;
            }
            button:hover {
                transform: translateY(-2px);
            }
            .results {
                margin-top: 30px;
            }
            .result-item {
                background: #f8f9fa;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                padding: 20px;
                margin-bottom: 15px;
                transition: transform 0.2s;
            }
            .result-item:hover {
                transform: translateY(-2px);
                box-shadow: 0 5px 15px rgba(0,0,0,0.1);
            }
            .result-header {
                display: flex;
                justify-content: between;
                align-items: center;
                margin-bottom: 10px;
            }
            .language-badge {
                display: inline-block;
                padding: 4px 12px;
                border-radius: 20px;
                font-size: 12px;
                font-weight: bold;
                color: white;
                margin-right: 10px;
            }
            .zh { background: #dc3545; }
            .en { background: #007bff; }
            .ja { background: #28a745; }
            .distance {
                font-size: 12px;
                color: #666;
                background: #e9ecef;
                padding: 4px 8px;
                border-radius: 4px;
            }
            .document-content {
                line-height: 1.6;
                color: #333;
                margin-bottom: 10px;
                white-space: pre-wrap;
            }
            .metadata {
                font-size: 12px;
                color: #666;
                border-top: 1px solid #e9ecef;
                padding-top: 10px;
            }
            .loading {
                text-align: center;
                padding: 40px;
                color: #666;
            }
            .error {
                background: #f8d7da;
                color: #721c24;
                padding: 15px;
                border-radius: 8px;
                border: 1px solid #f5c6cb;
            }
            .sample-queries {
                margin-top: 20px;
                padding: 20px;
                background: #f8f9fa;
                border-radius: 8px;
            }
            .sample-query {
                display: inline-block;
                margin: 5px;
                padding: 8px 15px;
                background: white;
                border: 1px solid #ddd;
                border-radius: 20px;
                cursor: pointer;
                font-size: 14px;
                transition: all 0.2s;
            }
            .sample-query:hover {
                background: #667eea;
                color: white;
                border-color: #667eea;
            }
            /* Chat Interface Styles */
            .chat-container {
                height: 600px;
                border: 2px solid #eee;
                border-radius: 10px;
                display: flex;
                flex-direction: column;
            }
            .chat-messages {
                flex: 1;
                overflow-y: auto;
                padding: 20px;
                background: #f8f9fa;
            }
            .message {
                margin-bottom: 20px;
                animation: fadeIn 0.3s ease-in;
            }
            .message.user {
                text-align: right;
            }
            .message.assistant {
                text-align: left;
            }
            .message-bubble {
                display: inline-block;
                max-width: 70%;
                padding: 15px 20px;
                border-radius: 20px;
                word-wrap: break-word;
                line-height: 1.4;
            }
            .message.user .message-bubble {
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                color: white;
            }
            .message.assistant .message-bubble {
                background: white;
                border: 1px solid #ddd;
                color: #333;
            }
            .message-sources {
                margin-top: 10px;
                font-size: 12px;
                opacity: 0.8;
            }
            .source-item {
                background: #e9ecef;
                padding: 5px 10px;
                margin: 2px;
                border-radius: 15px;
                display: inline-block;
                cursor: pointer;
            }
            .chat-input-container {
                padding: 20px;
                border-top: 1px solid #eee;
                background: white;
                border-bottom-left-radius: 10px;
                border-bottom-right-radius: 10px;
            }
            .chat-input-box {
                display: flex;
                gap: 10px;
            }
            .chat-input {
                flex: 1;
                padding: 15px;
                border: 2px solid #ddd;
                border-radius: 25px;
                font-size: 16px;
                outline: none;
                resize: none;
                max-height: 100px;
                min-height: 50px;
            }
            .chat-input:focus {
                border-color: #667eea;
            }
            .send-button {
                padding: 15px 25px;
                border-radius: 25px;
                background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                border: none;
                color: white;
                cursor: pointer;
                font-weight: bold;
                transition: transform 0.2s;
            }
            .send-button:hover {
                transform: scale(1.05);
            }
            .send-button:disabled {
                opacity: 0.6;
                cursor: not-allowed;
                transform: none;
            }
            .typing-indicator {
                text-align: left;
                margin-bottom: 20px;
            }
            .typing-bubble {
                display: inline-block;
                background: white;
                border: 1px solid #ddd;
                padding: 15px 20px;
                border-radius: 20px;
                color: #666;
            }
            .typing-dots {
                display: inline-block;
            }
            .typing-dots span {
                animation: blink 1.4s infinite both;
                font-size: 18px;
            }
            .typing-dots span:nth-child(2) { animation-delay: 0.2s; }
            .typing-dots span:nth-child(3) { animation-delay: 0.4s; }
            @keyframes blink {
                0%, 80%, 100% { opacity: 0; }
                40% { opacity: 1; }
            }
            @keyframes fadeIn {
                from { opacity: 0; transform: translateY(10px); }
                to { opacity: 1; transform: translateY(0); }
            }
        </style>
    </head>
    <body>
        <div class="container">
            <h1>霧峰林家 Wufeng Lin Family</h1>
            <p class="subtitle">Multilingual Historical Search & AI Chat • Chinese • English • Japanese</p>
            
            <!-- Tab Navigation -->
            <div class="tabs">
                <div class="tab active" onclick="switchTab('search')">🔍 Search Documents</div>
                <div class="tab" onclick="switchTab('chat')">💬 AI Chat Assistant</div>
            </div>
            
            <!-- Search Tab Content -->
            <div id="search-tab" class="tab-content active">
                <div class="search-box">
                    <input type="text" id="searchInput" placeholder="Search historical content... (e.g., 林獻堂, education, 文化)" />
                    <select id="languageSelect">
                        <option value="all">All Languages</option>
                        <option value="zh">Chinese (中文)</option>
                        <option value="en">English</option>
                        <option value="ja">Japanese (日本語)</option>
                    </select>
                    <button onclick="performSearch()">Search</button>
                </div>
                
                <div class="sample-queries">
                    <strong>Sample Queries:</strong>
                    <span class="sample-query" onclick="searchSample('林獻堂')">林獻堂</span>
                    <span class="sample-query" onclick="searchSample('education')">education</span>
                    <span class="sample-query" onclick="searchSample('文化')">文化</span>
                    <span class="sample-query" onclick="searchSample('Taiwan Cultural Association')">Taiwan Cultural Association</span>
                    <span class="sample-query" onclick="searchSample('樟脑')">樟脑</span>
                    <span class="sample-query" onclick="searchSample('family history')">family history</span>
                </div>
                
                <div id="searchResults" class="results"></div>
            </div>
            
            <!-- Chat Tab Content -->
            <div id="chat-tab" class="tab-content">
                <div class="chat-container">
                    <div class="chat-messages" id="chatMessages">
                        <div class="message assistant">
                            <div class="message-bubble">
                                Hello! I'm your AI assistant for the Wufeng Lin Family historical collection. You can ask me questions about:
                                <br><br>
                                • 霧峰林家的歷史和重要人物 (History and important figures)
                                <br>
                                • Family contributions to Taiwan's development
                                <br>
                                • 林家と台湾の文化発展 (Cultural development)
                                <br>
                                • Educational and political activities
                                <br><br>
                                Ask me anything about the Lin family history in Chinese, English, or Japanese!
                            </div>
                        </div>
                    </div>
                    <div class="chat-input-container">
                        <div class="chat-input-box">
                            <textarea id="chatInput" class="chat-input" placeholder="Ask me about the Wufeng Lin Family... (e.g., Tell me about Lin Xiantang's role in Taiwan's education)" rows="1"></textarea>
                            <button id="sendButton" class="send-button" onclick="sendMessage()">Send</button>
                        </div>
                    </div>
                </div>
                
                <div class="sample-queries" style="margin-top: 20px;">
                    <strong>Sample Questions:</strong>
                    <span class="sample-query" onclick="askSample('Tell me about Lin Xiantang and his contributions to Taiwan')">Lin Xiantang's contributions</span>
                    <span class="sample-query" onclick="askSample('霧峰林家在台灣文化發展中扮演什麼角色？')">文化角色</span>
                    <span class="sample-query" onclick="askSample('What was the Taiwan Cultural Association?')">Taiwan Cultural Association</span>
                    <span class="sample-query" onclick="askSample('林家の教育事業について教えて')">教育事業</span>
                </div>
            </div>
            
            <div id="results" class="results"></div>
        </div>

        <script>
            // Tab switching functionality
            function switchTab(tabName) {
                // Hide all tab contents
                document.querySelectorAll('.tab-content').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Remove active class from all tabs
                document.querySelectorAll('.tab').forEach(tab => {
                    tab.classList.remove('active');
                });
                
                // Show selected tab content
                document.getElementById(tabName + '-tab').classList.add('active');
                
                // Add active class to clicked tab
                event.target.classList.add('active');
            }
            
            // Search functionality
            async function performSearch() {
                const query = document.getElementById('searchInput').value.trim();
                const language = document.getElementById('languageSelect').value;
                const resultsDiv = document.getElementById('searchResults');
                
                if (!query) {
                    alert('Please enter a search query');
                    return;
                }
                
                resultsDiv.innerHTML = '<div class="loading">🔍 Searching across multilingual collections...</div>';
                
                try {
                    const response = await fetch('/search', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            query: query,
                            language: language,
                            limit: 10
                        })
                    });
                    
                    if (!response.ok) {
                        throw new Error(`HTTP error! status: ${response.status}`);
                    }
                    
                    const data = await response.json();
                    displayResults(data);
                    
                } catch (error) {
                    resultsDiv.innerHTML = `<div class="error">❌ Search failed: ${error.message}</div>`;
                }
            }
            
            function displayResults(data) {
                const resultsDiv = document.getElementById('results');
                
                if (data.results.length === 0) {
                    resultsDiv.innerHTML = '<div class="error">No results found. Try different keywords.</div>';
                    return;
                }
                
                let html = `<h3>Found ${data.total_results} results for "${data.query}"</h3>`;
                
                data.results.forEach(result => {
                    const langClass = result.language === 'zh' ? 'zh' : result.language === 'en' ? 'en' : 'ja';
                    const langName = result.language === 'zh' ? 'Chinese' : result.language === 'en' ? 'English' : 'Japanese';
                    
                    html += `
                        <div class="result-item">
                            <div class="result-header">
                                <span class="language-badge ${langClass}">${langName}</span>
                                <span class="distance">Similarity: ${(1 - result.distance / 100).toFixed(3)}</span>
                            </div>
                            <div class="document-content">${result.document}</div>
                            <div class="metadata">
                                Source: ${result.metadata.source} • 
                                Position: ${result.metadata.start_position}-${result.metadata.end_position} •
                                Embedding: ${result.metadata.embedding_model}
                            </div>
                        </div>
                    `;
                });
                
                resultsDiv.innerHTML = html;
            }
            
            function searchSample(query) {
                document.getElementById('searchInput').value = query;
                performSearch();
            }
            
            // Enable search on Enter key
            document.getElementById('searchInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter') {
                    performSearch();
                }
            });
            
            // Chat functionality
            let conversationId = null;
            
            async function sendMessage() {
                const chatInput = document.getElementById('chatInput');
                const message = chatInput.value.trim();
                
                if (!message) return;
                
                const chatMessages = document.getElementById('chatMessages');
                const sendButton = document.getElementById('sendButton');
                
                // Add user message
                addMessage('user', message);
                chatInput.value = '';
                sendButton.disabled = true;
                
                // Show typing indicator
                showTypingIndicator();
                
                try {
                    const response = await fetch('/chat', {
                        method: 'POST',
                        headers: {
                            'Content-Type': 'application/json',
                        },
                        body: JSON.stringify({
                            message: message,
                            language: 'auto',
                            conversation_id: conversationId
                        })
                    });
                    
                    const data = await response.json();
                    
                    if (response.ok) {
                        conversationId = data.conversation_id;
                        hideTypingIndicator();
                        addMessage('assistant', data.response, data.sources);
                    } else {
                        hideTypingIndicator();
                        addMessage('assistant', `Error: ${data.detail || 'Unknown error occurred'}`);
                    }
                } catch (error) {
                    hideTypingIndicator();
                    addMessage('assistant', `Connection error: ${error.message}`);
                } finally {
                    sendButton.disabled = false;
                }
            }
            
            function addMessage(sender, content, sources = null) {
                const chatMessages = document.getElementById('chatMessages');
                const messageDiv = document.createElement('div');
                messageDiv.className = `message ${sender}`;
                
                let sourcesHtml = '';
                if (sources && sources.length > 0) {
                    sourcesHtml = '<div class="message-sources">';
                    sourcesHtml += '<strong>Sources:</strong> ';
                    sources.forEach((source, index) => {
                        sourcesHtml += `<span class="source-item" title="${source.document.substring(0, 100)}...">${source.language.toUpperCase()} Doc ${index + 1}</span>`;
                    });
                    sourcesHtml += '</div>';
                }
                
                messageDiv.innerHTML = `
                    <div class="message-bubble">
                        ${content.replace(/\\n/g, '<br>')}
                        ${sourcesHtml}
                    </div>
                `;
                
                chatMessages.appendChild(messageDiv);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
            
            function showTypingIndicator() {
                const chatMessages = document.getElementById('chatMessages');
                const typingDiv = document.createElement('div');
                typingDiv.className = 'typing-indicator';
                typingDiv.id = 'typingIndicator';
                typingDiv.innerHTML = `
                    <div class="typing-bubble">
                        <div class="typing-dots">
                            <span>•</span><span>•</span><span>•</span>
                        </div>
                    </div>
                `;
                chatMessages.appendChild(typingDiv);
                chatMessages.scrollTop = chatMessages.scrollHeight;
            }
            
            function hideTypingIndicator() {
                const typingIndicator = document.getElementById('typingIndicator');
                if (typingIndicator) {
                    typingIndicator.remove();
                }
            }
            
            function askSample(question) {
                document.getElementById('chatInput').value = question;
                sendMessage();
            }
            
            // Auto-resize chat input
            document.getElementById('chatInput').addEventListener('input', function() {
                this.style.height = 'auto';
                this.style.height = Math.min(this.scrollHeight, 100) + 'px';
            });
            
            // Send message on Enter (but allow Shift+Enter for new lines)
            document.getElementById('chatInput').addEventListener('keypress', function(e) {
                if (e.key === 'Enter' && !e.shiftKey) {
                    e.preventDefault();
                    sendMessage();
                }
            });
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/search", response_model=SearchResponse)
async def search_endpoint(query: SearchQuery):
    """Search across multilingual collections."""
    results = search_documents(query.query, query.language or "auto", query.limit or 5)
    
    return SearchResponse(
        query=query.query,
        results=results,
        total_results=len(results)
    )


@app.post("/chat", response_model=ChatResponse)
async def chat_endpoint(query: ChatQuery):
    """Chat with AI assistant using RAG."""
    import uuid
    
    # Generate conversation ID if not provided
    conversation_id = query.conversation_id or str(uuid.uuid4())
    
    # Search for relevant documents
    relevant_docs = search_documents(query.message, query.language or "auto", limit=5)
    
    # Generate AI response
    ai_response = await generate_ai_response(query.message, relevant_docs, query.language or "auto")
    
    return ChatResponse(
        message=query.message,
        response=ai_response,
        sources=relevant_docs[:3],  # Return top 3 sources
        conversation_id=conversation_id,
        language=query.language or "auto"
    )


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
    print("🚀 Starting Wufeng Lin Family Search & Chat Interface...")
    print("📚 Multilingual semantic search & AI chat: Chinese, English, Japanese")
    print("🤖 AI Assistant powered by OpenAI + RAG")
    print("🌐 Access at: http://localhost:8080")
    
    uvicorn.run(
        "web_interface:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
