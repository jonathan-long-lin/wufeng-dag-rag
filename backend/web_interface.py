#!/usr/bin/env python3
"""
FastAPI web interface for Wufeng Lin Family multilingual semantic search.
"""

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel
import chromadb
from chromadb.config import Settings
import hashlib
from typing import List, Dict, Any, Optional
import uvicorn


app = FastAPI(
    title="Wufeng Lin Family Search",
    description="Multilingual semantic search across Chinese, English, and Japanese historical texts",
    version="1.0.0"
)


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


def simple_text_embedding(text: str, dimension: int = 384) -> List[float]:
    """Create a simple hash-based embedding (same as pipeline)."""
    hash_object = hashlib.md5(text.encode())
    hash_hex = hash_object.hexdigest()
    
    embedding = []
    for i in range(0, len(hash_hex), 2):
        val = int(hash_hex[i:i+2], 16) / 255.0
        embedding.append(val)
    
    while len(embedding) < dimension:
        embedding.extend(embedding[:min(len(embedding), dimension - len(embedding))])
    
    return embedding[:dimension]


def get_chroma_client():
    """Get ChromaDB client."""
    try:
        return chromadb.HttpClient(
            host="localhost",
            port=8000,
            settings=Settings(allow_reset=True)
        )
    except Exception as e:
        raise HTTPException(status_code=503, detail=f"ChromaDB connection failed: {str(e)}")


@app.get("/", response_class=HTMLResponse)
async def search_interface():
    """Serve the search interface."""
    html_content = """
    <!DOCTYPE html>
    <html lang="en">
    <head>
        <meta charset="UTF-8">
        <meta name="viewport" content="width=device-width, initial-scale=1.0">
        <title>Wufeng Lin Family Search</title>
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
        </style>
    </head>
    <body>
        <div class="container">
            <h1>霧峰林家 Wufeng Lin Family</h1>
            <p class="subtitle">Multilingual Historical Search • Chinese • English • Japanese</p>
            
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
            
            <div id="results" class="results"></div>
        </div>

        <script>
            async function performSearch() {
                const query = document.getElementById('searchInput').value.trim();
                const language = document.getElementById('languageSelect').value;
                const resultsDiv = document.getElementById('results');
                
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
        </script>
    </body>
    </html>
    """
    return HTMLResponse(content=html_content)


@app.post("/search", response_model=SearchResponse)
async def search_documents(query: SearchQuery):
    """Search across multilingual collections."""
    client = get_chroma_client()
    
    # Define collections to search
    collections_map = {
        "zh": "wufeng_lin_family_text",
        "en": "wufeng_lin_family_text_en", 
        "ja": "wufeng_lin_family_text_ja"
    }
    
    if query.language == "all":
        collections_to_search = list(collections_map.items())
    else:
        if query.language not in collections_map:
            raise HTTPException(status_code=400, detail=f"Invalid language: {query.language}")
        collections_to_search = [(query.language, collections_map[query.language])]
    
    all_results = []
    query_embedding = simple_text_embedding(query.query)
    
    for lang_code, collection_name in collections_to_search:
        try:
            collection = client.get_collection(collection_name)
            results = collection.query(
                query_embeddings=[query_embedding],
                n_results=query.limit or 5,
                include=['documents', 'metadatas', 'distances']
            )
            
            # Process results safely
            try:
                documents = results.get('documents')
                if documents and len(documents) > 0 and documents[0]:
                    docs_list = documents[0]
                    
                    # Safely get metadatas
                    metas_list = []
                    metadatas = results.get('metadatas')
                    if metadatas and len(metadatas) > 0 and metadatas[0]:
                        metas_list = metadatas[0]
                    
                    # Safely get distances
                    dists_list = []
                    distances = results.get('distances')
                    if distances and len(distances) > 0 and distances[0]:
                        dists_list = distances[0]
                    
                    # Process each document
                    for i, doc in enumerate(docs_list):
                        metadata_dict = {}
                        if i < len(metas_list) and metas_list[i]:
                            metadata_dict = {str(k): v for k, v in metas_list[i].items()}
                        
                        distance_val = 0.0
                        if i < len(dists_list):
                            distance_val = float(dists_list[i])
                        
                        all_results.append(SearchResult(
                            collection=collection_name,
                            language=lang_code,
                            document=str(doc),
                            metadata=metadata_dict,
                            distance=distance_val
                        ))
            except Exception as result_error:
                print(f"Error processing results from {collection_name}: {result_error}")
                continue
                    
        except Exception as e:
            # Log error but continue with other collections
            print(f"Error searching {collection_name}: {e}")
            continue
    
    # Sort by distance (lower is better)
    all_results.sort(key=lambda x: x.distance)
    
    return SearchResponse(
        query=query.query,
        results=all_results[:query.limit],
        total_results=len(all_results)
    )


@app.get("/health")
async def health_check():
    """Health check endpoint."""
    try:
        client = get_chroma_client()
        client.heartbeat()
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
    print("🚀 Starting Wufeng Lin Family Search Interface...")
    print("📚 Multilingual semantic search: Chinese, English, Japanese")
    print("🌐 Access at: http://localhost:8080")
    
    uvicorn.run(
        "web_interface:app",
        host="0.0.0.0",
        port=8080,
        reload=True,
        log_level="info"
    )
