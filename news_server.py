
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from newsapi import NewsApiClient
import os
from typing import List, Dict, Any
from dotenv import load_dotenv

load_dotenv() 

# Initialize NewsAPI client
api_key = os.getenv("NEWS_API_KEY")
if not api_key:
    raise ValueError("NEWS_API_KEY environment variable is required")

newsapi = NewsApiClient(api_key=api_key)

# Create FastAPI app
app = FastAPI(title="MCP News API Server", version="1.0.0")

# Pydantic models
class TopicRequest(BaseModel):
    topic: str
    page_size: int = 5

class NewsResponse(BaseModel):
    topic: str
    total_results: int
    content: List[str]

class ToolInfo(BaseModel):
    name: str
    description: str
    inputSchema: Dict[str, Any]

# Health check endpoint
@app.get("/health")
async def health_check():
    return {"status": "healthy", "message": "MCP News API Server is running"}

# List available tools endpoint
@app.get("/tools")
async def list_tools():
    tools = [
        {
            "name": "get_top_headlines",
            "description": "Fetch top headlines for a given topic",
            "inputSchema": {
                "type": "object",
                "properties": {
                    "topic": {"type": "string", "description": "Topic to search for"},
                    "page_size": {"type": "integer", "description": "Number of articles to return (default: 5)"}
                },
                "required": ["topic"]
            }
        }
    ]
    return {"tools": tools}

# Get top headlines endpoint
@app.post("/get_top_headlines", response_model=NewsResponse)
async def get_top_headlines(request: TopicRequest):
    try:
        # Get articles from NewsAPI
        articles = newsapi.get_everything(
            q=request.topic, 
            page_size=request.page_size,
            language='en',
            sort_by='relevancy'
        )
        
        # Extract headlines and sources
        headlines = []
        for article in articles.get("articles", []):
            title = article.get("title", "No title")
            source = article.get("source", {}).get("name", "Unknown source")
            headlines.append(f"{title} — {source}")
        
        return NewsResponse(
            topic=request.topic,
            total_results=articles.get("totalResults", 0),
            content=headlines
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error fetching news: {str(e)}")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)